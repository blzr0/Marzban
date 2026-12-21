import hashlib
import json
import socket
import re
import ssl
import tempfile
import threading
import time
from collections import deque
from contextlib import contextmanager
from typing import List

import grpc
import requests
import rpyc
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.poolmanager import PoolManager
from websocket import WebSocketConnectionClosedException, WebSocketTimeoutException, create_connection

from app.xray.config import XRayConfig
from xray_api import XRay as XRayAPI


def string_to_temp_file(content: str):
    file = tempfile.NamedTemporaryFile(mode='w+t')
    file.write(content)
    file.flush()
    return file


def config_fingerprint(config: dict) -> str:
    """Hash of what needs an Xray restart to apply: the config minus users
    (synced live over the API instead) and minus the panel's own API inbound,
    whose port is picked at random on every panel start and which the node
    replaces with its own anyway.
    """
    stripped = {key: value for key, value in config.items() if key != "inbounds"}
    stripped["inbounds"] = [
        {**inbound, "settings": {k: v for k, v in (inbound.get("settings") or {}).items() if k != "clients"}}
        for inbound in config.get("inbounds", [])
        if inbound.get("tag") != "API_INBOUND"
    ]
    return hashlib.sha256(json.dumps(stripped, sort_keys=True).encode()).hexdigest()


class SANIgnoringAdaptor(HTTPAdapter):
    def init_poolmanager(self, connections, maxsize, block=False):
        self.poolmanager = PoolManager(num_pools=connections,
                                       maxsize=maxsize,
                                       block=block,
                                       assert_hostname=False)


NODE_STATUS_UNSUPPORTED = "Node doesn't expose live status - update Marzban-node"
# the dashboard keys its "trust new certificate" button off this prefix
NODE_CERT_CHANGED = ("Node certificate changed - if the node was reinstalled, "
                     "trust its new certificate in the panel")
# same prefix, so the dashboard offers the same button
NODE_CERT_PINNED_NOT_REST = ("Node certificate is pinned, but the node doesn't answer over REST - "
                             "if it was switched to RPyC, trust its certificate in the panel")


def same_cert(a: str, b: str) -> bool:
    try:
        return ssl.PEM_cert_to_DER_cert(a) == ssl.PEM_cert_to_DER_cert(b)
    except ValueError:
        return False


class NodeCertChangedError(ConnectionError):
    def __init__(self):
        super().__init__(NODE_CERT_CHANGED)


class NodeCertPinnedNotRESTError(ConnectionError):
    def __init__(self, detail: str):
        super().__init__(f"{NODE_CERT_PINNED_NOT_REST} ({detail})")


class NodeAPIError(Exception):
    def __init__(self, status_code, detail):
        self.status_code = status_code
        self.detail = detail


class ReSTXRayNode:
    def __init__(self,
                 address: str,
                 port: int,
                 api_port: int,
                 ssl_key: str,
                 ssl_cert: str,
                 usage_coefficient: float = 1,
                 server_cert: str = None):

        self.address = address
        self.port = port
        self.api_port = api_port
        self.ssl_key = ssl_key
        self.ssl_cert = ssl_cert
        self.usage_coefficient = usage_coefficient
        # pinned node certificate; None until the first successful connect
        self.server_cert = server_cert

        self._keyfile = string_to_temp_file(ssl_key)
        self._certfile = string_to_temp_file(ssl_cert)

        self.session = requests.Session()
        self.session.mount('https://', SANIgnoringAdaptor())
        self.session.cert = (self._certfile.name, self._keyfile.name)

        self._session_id = None
        self._rest_api_url = f"https://{self.address.strip('/')}:{self.port}"

        self._ssl_context = None
        self._logs_ws_url = f"wss://{self.address.strip('/')}:{self.port}/logs"
        self._logs_queues = []
        self._logs_bg_thread = threading.Thread(target=self._bg_fetch_logs, daemon=True)

        self._api = None
        self._started = False
        self.attached = False

    def _prepare_config(self, config: XRayConfig):
        for inbound in config.get("inbounds", []):
            streamSettings = inbound.get("streamSettings") or {}
            tlsSettings = streamSettings.get("tlsSettings") or {}
            certificates = tlsSettings.get("certificates") or []
            for certificate in certificates:
                if certificate.get("certificateFile"):
                    with open(certificate['certificateFile']) as file:
                        certificate['certificate'] = [
                            line.strip() for line in file.readlines()
                        ]
                        del certificate['certificateFile']

                if certificate.get("keyFile"):
                    with open(certificate['keyFile']) as file:
                        certificate['key'] = [
                            line.strip() for line in file.readlines()
                        ]
                        del certificate['keyFile']

        return config

    def make_request(self, path: str, timeout: int, **params):
        try:
            res = self.session.post(self._rest_api_url + path, timeout=timeout,
                                    json={"session_id": self._session_id, **params})
            data = res.json()
        except Exception as e:
            exc = NodeAPIError(0, str(e))
            raise exc

        if res.status_code == 200:
            return data
        else:
            exc = NodeAPIError(res.status_code, data['detail'])
            raise exc

    @property
    def connected(self):
        if not self._session_id:
            return False
        try:
            self.make_request("/ping", timeout=15)
            return True
        except NodeAPIError:
            return False

    @property
    def started(self):
        try:
            res = self.make_request("/", timeout=15)
            return res.get('started', False)
        except NodeAPIError:
            return False

    @property
    def api(self):
        if not self._session_id:
            raise ConnectionError("Node is not connected")

        if not self._api:
            if self._started is True:
                self._api = XRayAPI(
                    address=self.address,
                    port=self.api_port,
                    ssl_cert=self._node_cert.encode(),
                    ssl_target_name="localhost"
                )
            else:
                raise ConnectionError("Node is not started")

        return self._api

    def connect(self):
        cert = ssl.get_server_certificate((self.address, self.port), timeout=10)
        if self.server_cert and not same_cert(cert, self.server_cert):
            raise NodeCertChangedError()
        # trust only this certificate from here on: requests, the logs
        # websocket and the gRPC API all verify against it
        self._node_cert = self.server_cert or cert
        self._node_certfile = string_to_temp_file(self._node_cert)
        self.session.verify = self._node_certfile.name

        # no system CAs: with hostnames unchecked, any publicly signed
        # certificate would pass otherwise
        self._ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self._ssl_context.check_hostname = False
        self._ssl_context.verify_mode = ssl.CERT_REQUIRED
        self._ssl_context.load_cert_chain(certfile=self.session.cert[0], keyfile=self.session.cert[1])
        self._ssl_context.load_verify_locations(cadata=self._node_cert)

        try:
            res = self.make_request("/connect", timeout=15)
        except NodeAPIError as exc:
            # the pinned certificate matched, so this is our node, just not
            # speaking REST any more
            if exc.status_code == 0 and self.server_cert:
                raise NodeCertPinnedNotRESTError(exc.detail) from exc
            raise
        self._session_id = res['session_id']
        self.server_cert = self._node_cert

    def disconnect(self):
        self.make_request("/disconnect", timeout=10)
        self._session_id = None

    def get_version(self):
        res = self.make_request("/", timeout=3)
        return res.get('core_version')

    def get_status(self) -> dict:
        """Live Xray process/inbound status from the node's diagnostic
        /status route - GET, unauthenticated by session_id (see that route's
        own docstring), so this can't reuse make_request()'s POST+session_id
        shape.
        """
        try:
            res = self.session.get(self._rest_api_url + "/status", timeout=5)
        except Exception as e:
            raise NodeAPIError(0, str(e))

        if res.status_code == 200:
            return res.json()
        if res.status_code == 404:
            raise NodeAPIError(404, NODE_STATUS_UNSUPPORTED)
        raise NodeAPIError(res.status_code, res.text)

    def _open_api(self):
        self._api = XRayAPI(
            address=self.address,
            port=self.api_port,
            ssl_cert=self._node_cert.encode(),
            ssl_target_name="localhost"
        )

        try:
            grpc.channel_ready_future(self._api._channel).result(timeout=5)
        except grpc.FutureTimeoutError:
            raise ConnectionError('Failed to connect to node\'s API')

    def reopen_api(self) -> bool:
        """Rebuild just the gRPC channel to an already-running core. For when
        API calls fail but the node reports Xray healthy - a broken channel
        shouldn't cost a core restart.
        """
        try:
            self._open_api()
            self._api.get_sys_stats(timeout=6)
            self._started = True
            return True
        except Exception:
            return False

    def start(self, config: XRayConfig):
        if not self.connected:
            self.connect()

        config = self._prepare_config(config)
        fingerprint = config_fingerprint(config)
        self.attached = False

        # Node already running exactly this config (modulo users) for us:
        # attach to it instead of restarting, so a panel restart or a network
        # blip doesn't drop every client connection on the node. Users that
        # changed meanwhile are the caller's to sync (see attached).
        try:
            info = self.make_request("/", timeout=10)
        except NodeAPIError:
            info = {}
        if info.get("started") and info.get("config_fingerprint") == fingerprint:
            try:
                self._open_api()
                self._started = True
                self.attached = True
                return info
            except ConnectionError:
                pass  # can't reach the running core's API - restart below

        json_config = config.to_json()

        try:
            res = self.make_request("/start", timeout=10, config=json_config,
                                    config_fingerprint=fingerprint)
        except NodeAPIError as exc:
            if exc.detail == 'Xray is started already':
                return self.restart(config)
            else:
                raise exc

        self._started = True
        self._open_api()

        return res

    def stop(self):
        if not self.connected:
            self.connect()

        self.make_request('/stop', timeout=5)
        self._api = None
        self._started = False

    def restart(self, config: XRayConfig):
        if not self.connected:
            self.connect()

        config = self._prepare_config(config)
        self.attached = False

        res = self.make_request("/restart", timeout=10, config=config.to_json(),
                                config_fingerprint=config_fingerprint(config))

        self._started = True
        self._open_api()

        return res

    def _bg_fetch_logs(self):
        while self._logs_queues:
            try:
                websocket_url = f"{self._logs_ws_url}?session_id={self._session_id}&interval=0.7"
                ws = create_connection(websocket_url, sslopt={"context": self._ssl_context}, timeout=2)
                while self._logs_queues:
                    try:
                        logs = ws.recv()
                        for buf in self._logs_queues:
                            buf.append(logs)
                    except WebSocketConnectionClosedException:
                        break
                    except WebSocketTimeoutException:
                        pass
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(2)

    @contextmanager
    def get_logs(self):
        try:
            buf = deque(maxlen=100)
            self._logs_queues.append(buf)

            if not self._logs_bg_thread.is_alive():
                try:
                    self._logs_bg_thread.start()
                except RuntimeError:
                    self._logs_bg_thread = threading.Thread(target=self._bg_fetch_logs, daemon=True)
                    self._logs_bg_thread.start()

            yield buf

        finally:
            try:
                self._logs_queues.remove(buf)
            except ValueError:
                pass
            del buf


class RPyCXRayNode:
    def __init__(self,
                 address: str,
                 port: int,
                 api_port: int,
                 ssl_key: str,
                 ssl_cert: str,
                 usage_coefficient: float = 1):

        class Service(rpyc.Service):
            def __init__(self,
                         on_start_funcs: List[callable] = [],
                         on_stop_funcs: List[callable] = []):
                self.on_start_funcs = on_start_funcs
                self.on_stop_funcs = on_stop_funcs

            def exposed_on_start(self):
                for func in self.on_start_funcs:
                    threading.Thread(target=func).start()

            def exposed_on_stop(self):
                for func in self.on_stop_funcs:
                    threading.Thread(target=func).start()

            def add_startup_func(self, func):
                self.on_start_funcs.append(func)

            def add_shutdown_func(self, func):
                self.on_stop_funcs.append(func)

            def on_connect(self, conn):
                pass

            def on_disconnect(self, conn):
                pass

        self.address = address
        self.port = port
        self.api_port = api_port
        self.ssl_key = ssl_key
        self.ssl_cert = ssl_cert
        self.usage_coefficient = usage_coefficient

        self.started = False

        self._keyfile = string_to_temp_file(ssl_key)
        self._certfile = string_to_temp_file(ssl_cert)

        self._service = Service()
        self._api = None

    def disconnect(self):
        try:
            self.connection.close()
            del self.connection
        except AttributeError:
            pass

    def connect(self):
        self.disconnect()

        tries = 0
        while True:
            tries += 1
            self._node_cert = ssl.get_server_certificate((self.address, self.port))
            self._node_certfile = string_to_temp_file(self._node_cert)
            conn = rpyc.ssl_connect(self.address,
                                    self.port,
                                    service=self._service,
                                    keyfile=self._keyfile.name,
                                    certfile=self._certfile.name,
                                    ca_certs=self._node_certfile.name,
                                    keepalive=True)
            try:
                conn.ping()
                self.connection = conn
                break
            except EOFError as exc:
                if tries <= 3:
                    continue
                raise exc

    @property
    def connected(self):
        try:
            self.connection.ping()
            return (not self.connection.closed)
        except (AttributeError, EOFError, TimeoutError):
            self.disconnect()
            return False

    @property
    def remote(self):
        if not self.connected:
            self.connect()
        return self.connection.root

    @property
    def api(self):
        if not self.connected:
            raise ConnectionError("Node is not connected")

        if not self.started:
            raise ConnectionError("Node is not started")

        return self._api

    def get_version(self):
        return self.remote.fetch_xray_version()

    def get_status(self) -> dict:
        """Live Xray process/inbound status from the node's exposed
        status() RPyC method - same connection/auth as everything else here.

        Goes through self.connection directly, not self.remote: the latter
        reconnects when the link is down, and a read-only status poll must
        not re-establish the control connection behind operations.connect_node's
        back. The result is also copied into plain values here: brine doesn't
        pass dict/list by value, so what comes back is a netref whose fields
        would otherwise be fetched lazily - after the caller's error handling.
        """
        if not self.connected:
            raise ConnectionError("Node is not connected")

        try:
            remote = self.connection.root.status()
        except AttributeError:
            raise ConnectionError(NODE_STATUS_UNSUPPORTED)

        return {
            "xray_running": bool(remote["xray_running"]),
            "xray_pid": remote["xray_pid"],
            "xray_uptime_seconds": remote["xray_uptime_seconds"],
            "listening_sockets": [
                {"tag": s["tag"], "proto": s["proto"], "port": s["port"]}
                for s in remote["listening_sockets"]
            ],
            "xray_api_reachable": bool(remote["xray_api_reachable"]),
            "last_restart_reason": remote["last_restart_reason"],
            "last_error": remote["last_error"],
        }

    def _prepare_config(self, config: XRayConfig):
        for inbound in config.get("inbounds", []):
            streamSettings = inbound.get("streamSettings") or {}
            tlsSettings = streamSettings.get("tlsSettings") or {}
            certificates = tlsSettings.get("certificates") or []
            for certificate in certificates:
                if certificate.get("certificateFile"):
                    with open(certificate['certificateFile']) as file:
                        certificate['certificate'] = [
                            line.strip() for line in file.readlines()
                        ]
                        del certificate['certificateFile']

                if certificate.get("keyFile"):
                    with open(certificate['keyFile']) as file:
                        certificate['key'] = [
                            line.strip() for line in file.readlines()
                        ]
                        del certificate['keyFile']

        return config

    def start(self, config: XRayConfig):
        config = self._prepare_config(config)
        json_config = config.to_json()
        self.remote.start(json_config)
        self.started = True

        # connect to API
        self._api = XRayAPI(
            address=self.address,
            port=self.api_port,
            ssl_cert=self._node_cert.encode(),
            ssl_target_name="localhost"
        )
        try:
            grpc.channel_ready_future(self._api._channel).result(timeout=5)
        except grpc.FutureTimeoutError:

            start_time = time.time()
            end_time = start_time + 3  # check logs for 3 seconds
            last_log = ''
            with self.get_logs() as logs:
                while time.time() < end_time:
                    if logs:
                        last_log = logs[-1].strip().split('\n')[-1]
                    time.sleep(0.1)

            self.disconnect()

            if re.search(r'[Ff]ailed', last_log):
                raise RuntimeError(last_log)

            raise ConnectionError('Failed to connect to node\'s API')

    def stop(self):
        self.remote.stop()
        self.started = False
        self._api = None

    def restart(self, config: XRayConfig):
        self.started = False
        config = self._prepare_config(config)
        json_config = config.to_json()
        self.remote.restart(json_config)
        self.started = True

    @contextmanager
    def get_logs(self):
        if not self.connected:
            raise ConnectionError("Node is not connected")

        try:
            self.__curr_logs
        except AttributeError:
            self.__curr_logs = 0

        try:
            buf = deque(maxlen=100)

            if self.__curr_logs <= 0:
                self.__curr_logs = 1
                self.__bgsrv = rpyc.BgServingThread(self.connection)
            else:
                if not self.__bgsrv._active:
                    self.__bgsrv = rpyc.BgServingThread(self.connection)
                self.__curr_logs += 1

            logs = self.remote.fetch_logs(buf.append)
            yield buf

        finally:
            if self.__curr_logs <= 1:
                self.__curr_logs = 0
                self.__bgsrv.stop()
            else:
                if not self.__bgsrv._active:
                    self.__bgsrv = rpyc.BgServingThread(self.connection)
                self.__curr_logs -= 1

            if logs:
                logs.stop()

    def on_start(self, func: callable):
        self._service.add_startup_func(func)
        return func

    def on_stop(self, func: callable):
        self._service.add_shutdown_func(func)
        return func


class XRayNode:
    def __new__(self,
                address: str,
                port: int,
                api_port: int,
                ssl_key: str,
                ssl_cert: str,
                usage_coefficient: float = 1,
                server_cert: str = None):

        # A pinned certificate means the node was reached over REST before.
        # Never fall back to RPyC for it: that client trusts any certificate,
        # so whoever can break the probe below would get the full config.
        if server_cert:
            return ReSTXRayNode(
                address=address,
                port=port,
                api_port=api_port,
                ssl_key=ssl_key,
                ssl_cert=ssl_cert,
                usage_coefficient=usage_coefficient,
                server_cert=server_cert
            )

        # trying to detect what's the server of node
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            s.connect((address, port))
            s.send(b'HEAD / HTTP/1.0\r\n\r\n')
            s.recv(1024)
            s.close()
            # it might be uvicorn
            return ReSTXRayNode(
                address=address,
                port=port,
                api_port=api_port,
                ssl_key=ssl_key,
                ssl_cert=ssl_cert,
                usage_coefficient=usage_coefficient,
                server_cert=server_cert
            )
        except Exception:
            # if might be rpyc
            return RPyCXRayNode(
                address=address,
                port=port,
                api_port=api_port,
                ssl_key=ssl_key,
                ssl_cert=ssl_cert,
                usage_coefficient=usage_coefficient
            )
