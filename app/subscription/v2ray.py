import base64
import copy
import json
import urllib.parse as urlparse
from ipaddress import IPv6Address
from random import choice
from typing import Union
from urllib.parse import quote
from uuid import UUID

from jinja2.exceptions import TemplateNotFound

from app.settings import settings
from app.subscription.funcs import get_grpc_gun, get_grpc_multi
from app.templates import render_template
from app.utils.helpers import UUIDEncoder
from config import (
    EXTERNAL_CONFIG,
    GRPC_USER_AGENT_TEMPLATE,
    MUX_TEMPLATE,
    USER_AGENT_TEMPLATE,
    V2RAY_SETTINGS_TEMPLATE,
    V2RAY_SUBSCRIPTION_TEMPLATE,
)


class V2rayShareLink(str):
    def __init__(self):
        self.links = []

    @staticmethod
    def host_port(address: str, port: int) -> str:
        """`host:port` of a share link, with an IPv6 literal in brackets"""
        try:
            IPv6Address(address)
        except ValueError:
            return f"{address}:{port}"
        return f"[{address}]:{port}"

    def add_link(self, link):
        self.links.append(link)

    def render(self, reverse=False):
        if EXTERNAL_CONFIG:
            self.links.append(EXTERNAL_CONFIG)
        if reverse:
            self.links.reverse()
        return self.links

    def add(self, remark: str, address: str, inbound: dict, settings: dict):
        net = inbound["network"]
        multi_mode = inbound.get("multiMode", False)
        old_path: str = inbound["path"]

        if net in ["grpc", "gun"]:
            if multi_mode:
                path = get_grpc_multi(old_path)
            else:
                path = get_grpc_gun(old_path)
            if old_path.startswith("/"):
                path = quote(path, safe="-_.!~*'()")

        else:
            path = old_path

        if inbound["protocol"] == "vmess":
            link = self.vmess(
                remark=remark,
                address=address,
                port=inbound["port"],
                id=settings["id"],
                net=net,
                tls=inbound["tls"],
                sni=inbound.get("sni", ""),
                fp=inbound.get("fp", ""),
                alpn=inbound.get("alpn", ""),
                pbk=inbound.get("pbk", ""),
                sid=inbound.get("sid", ""),
                spx=inbound.get("spx", ""),
                host=inbound["host"],
                path=path,
                type=inbound["header_type"],
                ais=inbound.get("ais", ""),
                fs=inbound.get("fragment_setting", ""),
                multiMode=multi_mode,
                sc_max_each_post_bytes=inbound.get('scMaxEachPostBytes', 1000000),
                sc_max_concurrent_posts=inbound.get('scMaxConcurrentPosts', 100),
                sc_min_posts_interval_ms=inbound.get('scMinPostsIntervalMs', 30),
                x_padding_bytes=inbound.get("xPaddingBytes", "100-1000"),
                mode=inbound.get("mode", "auto"),
                noGRPCHeader=inbound.get("noGRPCHeader", False),
                heartbeatPeriod=inbound.get("heartbeatPeriod", 0),
                keepAlivePeriod=inbound.get("keepAlivePeriod", 0),
                xmux=inbound.get("xmux", {}),
                downloadSettings=inbound.get("downloadSettings"),
                xhttp_obfs=inbound.get("xhttp_obfs"),
            )

        elif inbound["protocol"] == "vless":
            link = self.vless(
                remark=remark,
                address=address,
                port=inbound["port"],
                id=settings["id"],
                flow=settings.get("flow", ""),
                encryption=inbound.get("encryption", ""),
                net=net,
                tls=inbound["tls"],
                sni=inbound.get("sni", ""),
                fp=inbound.get("fp", ""),
                alpn=inbound.get("alpn", ""),
                pbk=inbound.get("pbk", ""),
                sid=inbound.get("sid", ""),
                spx=inbound.get("spx", ""),
                host=inbound["host"],
                path=path,
                type=inbound["header_type"],
                ais=inbound.get("ais", ""),
                fs=inbound.get("fragment_setting", ""),
                multiMode=multi_mode,
                sc_max_each_post_bytes=inbound.get('scMaxEachPostBytes', 1000000),
                sc_max_concurrent_posts=inbound.get('scMaxConcurrentPosts', 100),
                sc_min_posts_interval_ms=inbound.get('scMinPostsIntervalMs', 30),
                x_padding_bytes=inbound.get("xPaddingBytes", "100-1000"),
                mode=inbound.get("mode", "auto"),
                noGRPCHeader=inbound.get("noGRPCHeader", False),
                heartbeatPeriod=inbound.get("heartbeatPeriod", 0),
                keepAlivePeriod=inbound.get("keepAlivePeriod", 0),
                xmux=inbound.get("xmux", {}),
                downloadSettings=inbound.get("downloadSettings"),
                xhttp_obfs=inbound.get("xhttp_obfs"),
            )

        elif inbound["protocol"] == "trojan":
            link = self.trojan(
                remark=remark,
                address=address,
                port=inbound["port"],
                password=settings["password"],
                flow=settings.get("flow", ""),
                net=net,
                tls=inbound["tls"],
                sni=inbound.get("sni", ""),
                fp=inbound.get("fp", ""),
                alpn=inbound.get("alpn", ""),
                pbk=inbound.get("pbk", ""),
                sid=inbound.get("sid", ""),
                spx=inbound.get("spx", ""),
                host=inbound["host"],
                path=path,
                type=inbound["header_type"],
                ais=inbound.get("ais", ""),
                fs=inbound.get("fragment_setting", ""),
                multiMode=multi_mode,
                sc_max_each_post_bytes=inbound.get('scMaxEachPostBytes', 1000000),
                sc_max_concurrent_posts=inbound.get('scMaxConcurrentPosts', 100),
                sc_min_posts_interval_ms=inbound.get('scMinPostsIntervalMs', 30),
                x_padding_bytes=inbound.get("xPaddingBytes", "100-1000"),
                mode=inbound.get("mode", "auto"),
                noGRPCHeader=inbound.get("noGRPCHeader", False),
                heartbeatPeriod=inbound.get("heartbeatPeriod", 0),
                keepAlivePeriod=inbound.get("keepAlivePeriod", 0),
                xmux=inbound.get("xmux", {}),
                downloadSettings=inbound.get("downloadSettings"),
                xhttp_obfs=inbound.get("xhttp_obfs"),
            )

        elif inbound["protocol"] == "shadowsocks":
            link = self.shadowsocks(
                remark=remark,
                address=address,
                port=inbound["port"],
                password=settings["password"],
                method=settings["method"],
            )

        elif inbound["protocol"] == "hysteria2":
            link = self.hysteria2(
                remark=remark,
                address=address,
                port=inbound["port"],
                password=settings["password"],
                sni=inbound.get("sni", ""),
                ais=bool(inbound.get("ais")),
                obfs_password=inbound.get("obfs_password", ""),
            )
        else:
            return

        self.add_link(link=link)

    @classmethod
    def vmess(
            cls,
            remark: str,
            address: str,
            port: int,
            id: Union[str, UUID],
            host="",
            net="tcp",
            path="",
            type="",
            tls="none",
            sni="",
            fp="",
            alpn="",
            pbk="",
            sid="",
            spx="",
            ais="",
            fs="",
            multiMode: bool = False,
            sc_max_each_post_bytes: int = 1000000,
            sc_max_concurrent_posts: int = 100,
            sc_min_posts_interval_ms: int = 30,
            x_padding_bytes: str = "100-1000",
            mode: str = "auto",
            noGRPCHeader: bool = False,
            heartbeatPeriod: int = 0,
            keepAlivePeriod: int = 0,
            xmux: dict = {},
            downloadSettings: dict = None,
            xhttp_obfs: dict = None,
    ):
        payload = {
            "add": address,
            "aid": "0",
            "host": host,
            "id": str(id),
            "net": net,
            "path": path,
            "port": port,
            "ps": remark,
            "scy": "auto",
            "tls": tls,
            "type": type,
            "v": "2",
        }

        if fs:
            payload["fragment"] = fs

        if tls == "tls":
            payload["sni"] = sni
            payload["fp"] = fp
            if alpn:
                payload["alpn"] = alpn
            if fs:
                payload["fragment"] = fs
            if ais:
                payload["allowInsecure"] = 1

        elif tls == "reality":
            payload["sni"] = sni
            payload["fp"] = fp
            payload["pbk"] = pbk
            payload["sid"] = sid
            if spx:
                payload["spx"] = spx

        if net == "grpc":
            if multiMode:
                payload["mode"] = "multi"
            else:
                payload["mode"] = "gun"

        elif net in ("splithttp", "xhttp"):
            extra = {
                "scMaxEachPostBytes": sc_max_each_post_bytes,
                "scMaxConcurrentPosts": sc_max_concurrent_posts,
                "scMinPostsIntervalMs": sc_min_posts_interval_ms,
                "xPaddingBytes": x_padding_bytes,
                "noGRPCHeader": noGRPCHeader,
            }
            xmux_out = dict(xmux) if xmux else {}
            if keepAlivePeriod > 0:
                xmux_out.setdefault("hKeepAlivePeriod", keepAlivePeriod)
            if xmux_out:
                extra["xmux"] = xmux_out
            if downloadSettings:
                extra["downloadSettings"] = downloadSettings
            if xhttp_obfs:
                extra.update(xhttp_obfs)
            payload["type"] = mode
            payload["extra"] = extra

        elif net == "ws":
            if heartbeatPeriod:
                payload["heartbeatPeriod"] = heartbeatPeriod

        return (
            "vmess://"
            + base64.b64encode(
                json.dumps(payload, sort_keys=True).encode("utf-8")
            ).decode()
        )

    @classmethod
    def vless(cls,
              remark: str,
              address: str,
              port: int,
              id: Union[str, UUID],
              net='ws',
              path='',
              host='',
              type='',
              flow='',
              encryption='',
              tls='none',
              sni='',
              fp='',
              alpn='',
              pbk='',
              sid='',
              spx='',
              ais='',
              fs="",
              multiMode: bool = False,
              sc_max_each_post_bytes: int = 1000000,
              sc_max_concurrent_posts: int = 100,
              sc_min_posts_interval_ms: int = 30,
              x_padding_bytes: str = "100-1000",
              mode: str = "auto",
              noGRPCHeader: bool = False,
              heartbeatPeriod: int = 0,
              keepAlivePeriod: int = 0,
              xmux: dict = {},
              downloadSettings: dict = None,
              xhttp_obfs: dict = None,
              ):

        payload = {
            "security": tls,
            "type": net,
            "headerType": type
        }
        if encryption:
            payload['encryption'] = encryption
        if flow and (tls in ('tls', 'reality') and net in ('tcp', 'raw', 'kcp') and type != 'http'):
            payload['flow'] = flow

        if net == 'grpc':
            payload['serviceName'] = path
            payload["authority"] = host
            if multiMode:
                payload["mode"] = "multi"
            else:
                payload["mode"] = "gun"

        elif net == 'quic':
            payload['key'] = path
            payload["quicSecurity"] = host

        elif net in ("splithttp", "xhttp"):
            payload["path"] = path
            payload["host"] = host
            payload["mode"] = mode
            extra = {
                "scMaxEachPostBytes": sc_max_each_post_bytes,
                "scMaxConcurrentPosts": sc_max_concurrent_posts,
                "scMinPostsIntervalMs": sc_min_posts_interval_ms,
                "xPaddingBytes": x_padding_bytes,
                "noGRPCHeader": noGRPCHeader,
            }
            xmux_out = dict(xmux) if xmux else {}
            if keepAlivePeriod > 0:
                xmux_out.setdefault("hKeepAlivePeriod", keepAlivePeriod)
            if xmux_out:
                extra["xmux"] = xmux_out
            if downloadSettings:
                extra["downloadSettings"] = downloadSettings
            if xhttp_obfs:
                extra.update(xhttp_obfs)
            payload["extra"] = json.dumps(extra, separators=(',', ':'))

        elif net == 'kcp':
            payload['seed'] = path
            payload["host"] = host

        elif net == "ws":
            payload["path"] = path
            payload["host"] = host
            if heartbeatPeriod:
                payload["heartbeatPeriod"] = heartbeatPeriod

        else:
            payload["path"] = path
            payload["host"] = host

        if tls == "tls":
            payload["sni"] = sni
            payload["fp"] = fp
            if alpn:
                payload["alpn"] = alpn
            if fs:
                payload["fragment"] = fs
            if ais:
                payload["allowInsecure"] = 1

        elif tls == "reality":
            payload["sni"] = sni
            payload["fp"] = fp
            payload["pbk"] = pbk
            payload["sid"] = sid
            if spx:
                payload["spx"] = spx

        return (
            "vless://"
            + f"{id}@{cls.host_port(address, port)}?"
            + urlparse.urlencode(payload)
            + f"#{(urlparse.quote(remark))}"
        )

    @classmethod
    def trojan(cls,
               remark: str,
               address: str,
               port: int,
               password: str,
               net='tcp',
               path='',
               host='',
               type='',
               flow='',
               tls='none',
               sni='',
               fp='',
               alpn='',
               pbk='',
               sid='',
               spx='',
               ais='',
               fs="",
               multiMode: bool = False,
               sc_max_each_post_bytes: int = 1000000,
               sc_max_concurrent_posts: int = 100,
               sc_min_posts_interval_ms: int = 30,
               x_padding_bytes: str = "100-1000",
               mode: str = "auto",
               noGRPCHeader: bool = False,
               heartbeatPeriod: int = 0,
               keepAlivePeriod: int = 0,
               xmux: dict = {},
               downloadSettings: dict = None,
               xhttp_obfs: dict = None,
               ):

        payload = {
            "security": tls,
            "type": net,
            "headerType": type
        }
        if flow and (tls in ('tls', 'reality') and net in ('tcp', 'raw', 'kcp') and type != 'http'):
            payload['flow'] = flow

        if net == 'grpc':
            payload['serviceName'] = path
            payload["authority"] = host
            if multiMode:
                payload["mode"] = "multi"
            else:
                payload["mode"] = "gun"

        elif net in ("splithttp", "xhttp"):
            payload["path"] = path
            payload["host"] = host
            payload["mode"] = mode
            extra = {
                "scMaxEachPostBytes": sc_max_each_post_bytes,
                "scMaxConcurrentPosts": sc_max_concurrent_posts,
                "scMinPostsIntervalMs": sc_min_posts_interval_ms,
                "xPaddingBytes": x_padding_bytes,
                "noGRPCHeader": noGRPCHeader,
            }
            xmux_out = dict(xmux) if xmux else {}
            if keepAlivePeriod > 0:
                xmux_out.setdefault("hKeepAlivePeriod", keepAlivePeriod)
            if xmux_out:
                extra["xmux"] = xmux_out
            if downloadSettings:
                extra["downloadSettings"] = downloadSettings
            if xhttp_obfs:
                extra.update(xhttp_obfs)
            payload["extra"] = json.dumps(extra, separators=(',', ':'))

        elif net == 'quic':
            payload['key'] = path
            payload["quicSecurity"] = host

        elif net == 'kcp':
            payload['seed'] = path
            payload["host"] = host

        elif net == "ws":
            payload["path"] = path
            payload["host"] = host
            if heartbeatPeriod:
                payload["heartbeatPeriod"] = heartbeatPeriod

        else:
            payload["path"] = path
            payload["host"] = host

        if tls == "tls":
            payload["sni"] = sni
            payload["fp"] = fp
            if alpn:
                payload["alpn"] = alpn
            if fs:
                payload["fragment"] = fs
            if ais:
                payload["allowInsecure"] = 1
        elif tls == "reality":
            payload["sni"] = sni
            payload["fp"] = fp
            payload["pbk"] = pbk
            payload["sid"] = sid
            if spx:
                payload["spx"] = spx

        return (
            "trojan://"
            + f"{urlparse.quote(password, safe=':')}@{cls.host_port(address, port)}?"
            + urlparse.urlencode(payload)
            + f"#{urlparse.quote(remark)}"
        )

    @classmethod
    def shadowsocks(
            cls, remark: str, address: str, port: int, password: str, method: str
    ):
        return (
            "ss://"
            + base64.b64encode(f"{method}:{password}".encode()).decode()
            + f"@{cls.host_port(address, port)}#{urlparse.quote(remark)}"
        )

    @classmethod
    def hysteria2(
        cls, remark: str, address: str, port: int, password: str,
        sni: str = "", ais: bool = False, obfs_password: str = "",
    ):
        """Inverse of app.subscription.link_parser.parse_share_link() for
        hysteria2 - what this generates must stay parseable by that function.
        """
        query = {}
        if sni:
            query["sni"] = sni
        if ais:
            query["insecure"] = "1"
        if obfs_password:
            query["obfs"] = "salamander"
            query["obfs-password"] = obfs_password
        query_string = f"?{urlparse.urlencode(query)}" if query else ""

        return (
            "hysteria2://"
            + f"{urlparse.quote(password, safe='')}@{cls.host_port(address, port)}"
            + query_string
            + f"#{urlparse.quote(remark)}"
        )


class V2rayJsonConfig(str):

    def __init__(self):
        self.config = []
        self.username = ""
        self.template = render_template(V2RAY_SUBSCRIPTION_TEMPLATE)
        self.mux_template = render_template(MUX_TEMPLATE)
        user_agent_data = json.loads(render_template(USER_AGENT_TEMPLATE))

        if 'list' in user_agent_data and isinstance(user_agent_data['list'], list):
            self.user_agent_list = user_agent_data['list']
        else:
            self.user_agent_list = []

        grpc_user_agent_data = json.loads(render_template(GRPC_USER_AGENT_TEMPLATE))

        if 'list' in grpc_user_agent_data and isinstance(grpc_user_agent_data['list'], list):
            self.grpc_user_agent_data = grpc_user_agent_data['list']
        else:
            self.grpc_user_agent_data = []

        try:
            self.settings = json.loads(render_template(V2RAY_SETTINGS_TEMPLATE))
        except TemplateNotFound:
            self.settings = {}

        del user_agent_data, grpc_user_agent_data

        # AUTO settings are read once per subscription, so one response never
        # mixes values changed in the dashboard halfway through.
        self.auto_enabled = settings.AUTO_SERVER_ENABLED
        self.auto_group_tags = settings.AUTO_SERVER_GROUPS
        self.auto_all_remark = settings.AUTO_SERVER_ALL_REMARK
        self.auto_exclude_protocols = settings.AUTO_SERVER_EXCLUDE_PROTOCOLS
        self.auto_probe_interval = settings.AUTO_SERVER_PROBE_INTERVAL
        # AUTO profile name -> [(remarks, proxy outbound, dialer outbound or None)].
        # Explicit groups are pre-created so they keep the AUTO_SERVER_GROUPS order;
        # automatic ones are appended in order of first appearance.
        self.auto_groups = {name: [] for name, _ in self.auto_group_tags}
        self.auto_all = []

    def add_config(self, remarks, outbounds, inbound_tag=None):
        json_template = json.loads(self.template)
        json_template["remarks"] = remarks
        json_template["outbounds"] = outbounds + json_template["outbounds"]
        self.config.append(json_template)

        if self.auto_enabled and inbound_tag:
            self.collect_auto_candidate(remarks, outbounds, inbound_tag)

    @staticmethod
    def auto_group_label(outbound: dict) -> str:
        protocol = outbound.get("protocol", "")
        if protocol == "hysteria":
            return "HY2"
        stream = outbound.get("streamSettings") or {}
        network = stream.get("network") or "tcp"
        parts = [protocol.upper(), "TCP" if network in ("tcp", "raw") else network.upper()]
        security = stream.get("security")
        if security and security != "none":
            parts.append("TLS" if security == "tls" else security.capitalize())
        return " ".join(parts)

    def collect_auto_candidate(self, remarks: str, outbounds: list, inbound_tag: str):
        proxy = next((o for o in outbounds if o.get("tag") == "proxy"), None)
        if proxy is None:
            return
        dialer = next((o for o in outbounds if o.get("tag") == "dialer"), None)
        candidate = (remarks, copy.deepcopy(proxy), copy.deepcopy(dialer) if dialer else None)

        if self.auto_group_tags:
            for name, tags in self.auto_group_tags:
                if inbound_tag in tags:
                    self.auto_groups[name].append(candidate)
        else:
            name = f"⚡ AUTO {self.auto_group_label(proxy)}"
            self.auto_groups.setdefault(name, []).append(candidate)

        if self.auto_all_remark and proxy.get("protocol", "").lower() not in self.auto_exclude_protocols:
            self.auto_all.append(candidate)

    def make_auto_config(self, remarks: str, candidates: list) -> dict:
        auto_outbounds, dialers = [], []
        for n, (server_remarks, proxy, dialer) in enumerate(candidates, start=1):
            proxy = copy.deepcopy(proxy)
            proxy["tag"] = f"auto-{n}-{server_remarks}"
            if dialer:
                dialer = copy.deepcopy(dialer)
                dialer["tag"] = f"dialer-{n}"
                proxy.setdefault("streamSettings", {}).setdefault("sockopt", {})["dialerProxy"] = dialer["tag"]
                dialers.append(dialer)
            auto_outbounds.append(proxy)

        config = json.loads(self.template)
        config["remarks"] = remarks
        config["outbounds"] = auto_outbounds + dialers + config.get("outbounds", [])

        observatory = config.get("observatory")
        if observatory:
            # the template brings its own probes; just make them cover our servers too
            selector = observatory.setdefault("subjectSelector", [])
            if "auto-" not in selector:
                selector.append("auto-")
        else:
            config["observatory"] = {
                "subjectSelector": ["auto-"],
                "probeUrl": "https://www.gstatic.com/generate_204",
                "probeInterval": self.auto_probe_interval,
                "enableConcurrency": True,
            }

        routing = config.setdefault("routing", {})
        routing.setdefault("balancers", []).append({
            "tag": "auto",
            "selector": ["auto-"],
            "strategy": {"type": "leastPing"},
            "fallbackTag": auto_outbounds[0]["tag"],
        })
        rules = routing.setdefault("rules", [])
        for rule in rules:
            # there is no single "proxy" outbound in an AUTO profile
            if rule.get("outboundTag") == "proxy":
                del rule["outboundTag"]
                rule["balancerTag"] = "auto"
        rules.append({"type": "field", "network": "tcp,udp", "balancerTag": "auto"})
        return config

    def insert_auto_configs(self):
        """Put the AUTO profiles at the top of the subscription. Call after all
        hosts are added (and reversed, if requested) but before extra links."""
        if not self.auto_enabled:
            return
        groups = []
        if self.auto_all_remark:
            groups.append((self.auto_all_remark, self.auto_all))
        groups.extend(self.auto_groups.items())
        self.config[:0] = [self.make_auto_config(name, candidates)
                           for name, candidates in groups if len(candidates) >= 2]

    def render(self, reverse=False):
        if reverse:
            self.config.reverse()
        return json.dumps(self.config, indent=4, cls=UUIDEncoder)

    @staticmethod
    def tls_config(sni=None, fp=None, alpn=None, ais: bool = False) -> dict:

        tlsSettings = {}
        if sni is not None:
            tlsSettings["serverName"] = sni

        tlsSettings['allowInsecure'] = ais if ais else False

        if fp:
            tlsSettings["fingerprint"] = fp
        if alpn:
            tlsSettings["alpn"] = [alpn] if not isinstance(
                alpn, list) else alpn

        tlsSettings["show"] = False

        return tlsSettings

    @staticmethod
    def reality_config(sni=None, fp=None, pbk=None, sid=None, spx=None) -> dict:

        realitySettings = {}
        if sni is not None:
            realitySettings["serverName"] = sni
        if fp:
            realitySettings["fingerprint"] = fp

        realitySettings["show"] = False

        if pbk:
            realitySettings["publicKey"] = pbk
        if sid:
            realitySettings["shortId"] = sid
        if spx:
            realitySettings["spiderX"] = spx

        return realitySettings

    def ws_config(self, path: str = "", host: str = "", random_user_agent: bool = False, heartbeatPeriod: int = 0) -> dict:
        wsSettings = copy.deepcopy(self.settings.get("wsSettings", {}))

        if "headers" not in wsSettings:
            wsSettings["headers"] = {}
        if path:
            wsSettings["path"] = path
        if host:
            wsSettings["host"] = host
        if random_user_agent:
            wsSettings["headers"]["User-Agent"] = choice(self.user_agent_list)
        if heartbeatPeriod:
            wsSettings["heartbeatPeriod"] = heartbeatPeriod

        return wsSettings

    def httpupgrade_config(self, path: str = "", host: str = "", random_user_agent: bool = False) -> dict:
        httpupgradeSettings = copy.deepcopy(self.settings.get("httpupgradeSettings", {}))

        if "headers" not in httpupgradeSettings:
            httpupgradeSettings["headers"] = {}
        if path:
            httpupgradeSettings["path"] = path
        if host:
            httpupgradeSettings["host"] = host
        if random_user_agent:
            httpupgradeSettings["headers"]["User-Agent"] = choice(
                self.user_agent_list)

        return httpupgradeSettings

    def splithttp_config(self, path: str = "", host: str = "", random_user_agent: bool = False,
                         sc_max_each_post_bytes: int = 1000000,
                         sc_max_concurrent_posts: int = 100,
                         sc_min_posts_interval_ms: int = 30,
                         x_padding_bytes: str = "100-1000",
                         xmux: dict = {},
                         mode: str = "auto",
                         noGRPCHeader: bool = False,
                         keepAlivePeriod: int = 0,
                         downloadSettings: dict = None,
                         xhttp_obfs: dict = None,
                         ) -> dict:
        config = copy.deepcopy(self.settings.get("splithttpSettings", {}))

        config["mode"] = mode
        if path:
            config["path"] = path
        if host:
            config["host"] = host
        if random_user_agent:
            config["headers"]["User-Agent"] = choice(
                self.user_agent_list)
        extra = config.setdefault("extra", {})
        extra.setdefault("scMaxEachPostBytes", sc_max_each_post_bytes)
        extra.setdefault("scMaxConcurrentPosts", sc_max_concurrent_posts)
        extra.setdefault("scMinPostsIntervalMs", sc_min_posts_interval_ms)
        extra.setdefault("xPaddingBytes", x_padding_bytes)
        extra["noGRPCHeader"] = noGRPCHeader
        xmux_out = dict(xmux) if xmux else {}
        if keepAlivePeriod > 0:
            xmux_out.setdefault("hKeepAlivePeriod", keepAlivePeriod)
        if xmux_out:
            extra["xmux"] = xmux_out
        if downloadSettings:
            extra["downloadSettings"] = downloadSettings
        if xhttp_obfs:
            extra.update(xhttp_obfs)

        return config

    def grpc_config(self, path: str = "", host: str = "", multiMode: bool = False,
                    random_user_agent: bool = False) -> dict:
        config = copy.deepcopy(self.settings.get("grpcSettings", {
            "idle_timeout": 60,
            "health_check_timeout": 20,
            "permit_without_stream": False,
            "initial_windows_size": 35538
        }))

        config["multiMode"] = multiMode

        if path:
            config["serviceName"] = path
        if host:
            config["authority"] = host

        if random_user_agent:
            config["user_agent"] = choice(self.grpc_user_agent_data)

        return config

    def tcp_config(self, headers="none", path: str = "", host: str = "", random_user_agent: bool = False) -> dict:
        if headers == "http":
            config = copy.deepcopy(self.settings.get("tcphttpSettings", {
                "header": {
                    "request": {
                        "headers": {
                            "Accept-Encoding": [
                                "gzip", "deflate"
                            ],
                            "Connection": [
                                "keep-alive"
                            ],
                            "Pragma": "no-cache"
                        },
                        "method": "GET",
                        "version": "1.1"
                    }
                }
            }))
        else:
            config = copy.deepcopy(self.settings.get("tcpSettings", self.settings.get("rawSettings", {
                "header": {
                    "type": "none"
                }
            })))
        if "header" not in config:
            config["header"] = {}

        if headers:
            config["header"]["type"] = headers

        if any((path, host, random_user_agent)):
            if "request" not in config["header"]:
                config["header"]["request"] = {}

        if any((random_user_agent, host)):
            if "headers" not in config["header"]["request"]:
                config["header"]["request"]["headers"] = {}

        if path:
            config["header"]["request"]["path"] = [path]

        if host:
            config["header"]["request"]["headers"]["Host"] = [host]

        if random_user_agent:
            config["header"]["request"]["headers"]["User-Agent"] = [
                choice(self.user_agent_list)]

        return config

    def http_config(self, net="http", path: str = "", host: str = "", random_user_agent: bool = False) -> dict:
        if net == "h2":
            config = copy.deepcopy(self.settings.get("h2Settings", {
                "header": {}
            }))
        elif net == "h3":
            config = copy.deepcopy(self.settings.get("h3Settings", {
                "header": {}
            }))
        else:
            config = self.settings.get("httpSettings", {
                "header": {}
            })
        if "header" not in config:
            config["header"] = {}

        config["path"] = path
        if host:
            config["host"] = [host]
        else:
            config["host"] = []
        if random_user_agent:
            config["headers"]["User-Agent"] = [
                choice(self.user_agent_list)]

        return config

    def quic_config(self, path=None, host=None, header=None) -> dict:
        quicSettings = copy.deepcopy(self.settings.get("quicSettings", {
            "security": "none",
            "header": {
                "type": "none"
            },
            "key": ""
        }))
        if "header" not in quicSettings:
            quicSettings["header"] = {"type": "none"}

        if path:
            quicSettings["key"] = path
        if host:
            quicSettings["security"] = host
        if header:
            quicSettings["header"]["type"] = header

        return quicSettings

    def kcp_config(self, seed=None, host=None, header=None, finalmask_udp: list = None,
                   inbound_kcp: dict = None) -> dict:
        kcpSettings = copy.deepcopy(self.settings.get("kcpSettings", {
            "header": {
                "type": "none"
            },
            "mtu": 1350,
            "tti": 50,
            "uplinkCapacity": 12,
            "downlinkCapacity": 100,
            "congestion": False,
            "readBufferSize": 2,
            "writeBufferSize": 2,
        }))
        if finalmask_udp:
            # header/seed are ignored by Xray 26+ anyway; the Finalmask
            # chain carries obfuscation/encryption instead
            kcpSettings.update(copy.deepcopy(inbound_kcp or {}))
            kcpSettings.pop("header", None)
            kcpSettings.pop("seed", None)
            xdns_mtu = self.xdns_client_mtu(finalmask_udp, host=host)
            if xdns_mtu:
                kcpSettings["mtu"] = min(kcpSettings.get("mtu", xdns_mtu), xdns_mtu)
            return kcpSettings

        if "header" not in kcpSettings:
            kcpSettings["header"] = {"type": "none"}

        if seed:
            kcpSettings["seed"] = seed
        if header:
            kcpSettings["header"]["type"] = header
        if host:
            kcpSettings["header"]["domain"] = host

        return kcpSettings

    @staticmethod
    def xdns_client_domain(xdns: dict, host: str = "") -> dict:
        """The one XDNS domain entry the client queries: the host's Host
        field, otherwise the first name listed in the inbound."""
        domains = xdns.get("domains") or [{}]
        name = host or next((n for d in domains for n in d.get("names") or []), "")
        # types/edns0 come from the entry that lists this domain
        domain = copy.deepcopy(next(
            (d for d in domains if name in (d.get("names") or [])), domains[0]))
        domain["names"] = [name]
        return domain

    @staticmethod
    def xdns_client_mtu(masks: list, host: str = "") -> int:
        """Largest client kcp MTU whose packet, once wrapped by the masks
        ahead of xdns, still fits one DNS query - anything bigger is split
        into several queries and a single lost one drops the whole packet,
        which kills the tunnel on lossy mobile resolvers. 0 without xdns.

        Mirrors Xray's xdns NewDomain() capacity (base32 in the query name,
        15 bytes of xdns header) and the mkcp-legacy overheads.
        """
        overhead = 0
        for mask in masks:
            mask_type = mask.get("type")
            settings = mask.get("settings") or {}
            if mask_type == "xdns":
                domain = V2rayJsonConfig.xdns_client_domain(settings, host)
                name = domain["names"][0].strip(".")
                if not name:
                    return 0
                # Xray fills names up to the 255-byte DNS limit, but resolvers
                # (Yandex, НСДИ) drop or SERVFAIL names right at it, so keep a
                # margin unless the inbound sets its own lenLimit
                len_limit = domain.get("lenLimit") or 247
                label_limit = domain.get("labelLimit") or 63
                free = len_limit - (len(name) + 1) - 1  # dnsmessage.Name.Length counts the root dot
                total = free // (label_limit + 1) * label_limit
                if free % (label_limit + 1) > 1:
                    total += free % (label_limit + 1) - 1
                mtu = total * 5 // 8 - 15 - overhead
                return mtu if mtu >= 21 else 0  # Xray's kcp minimum
            if mask_type == "mkcp-legacy":
                header = (settings.get("header") or "").lower()
                if not header:
                    overhead += 28 if settings.get("value") else 6  # aes128gcm / original
                elif header == "dns":
                    overhead += len(settings.get("value") or "www.baidu.com") + 18
                else:
                    overhead += 13  # dtls/wechat; srtp/utp/wireguard are 4
            elif mask_type != "filter":
                overhead += 32  # other masks: leave room rather than fragment
        return 0

    @staticmethod
    def client_finalmask_udp(masks: list, host: str = "") -> list:
        """Mirror an inbound's Finalmask UDP chain for the client, same order
        (e.g. mkcp-legacy aes128gcm has to stay ahead of xdns).

        "filter" only restricts inbound source IPs, so it's dropped. XDNS
        gets the client half: one domain (the host's Host field, otherwise
        the first one listed) plus the inbound's `resolvers`, which the
        server itself ignores.
        """
        client_masks = []
        for mask in masks:
            mask_type = mask.get("type")
            if mask_type == "filter":
                continue
            if mask_type == "xdns":
                xdns = mask.get("settings", {})
                settings = {"domains": [V2rayJsonConfig.xdns_client_domain(xdns, host)]}
                if xdns.get("resolvers"):
                    settings["resolvers"] = copy.deepcopy(xdns["resolvers"])
                if xdns.get("extraPoll"):
                    settings["extraPoll"] = xdns["extraPoll"]
                mask = {"type": "xdns", "settings": settings}
            client_masks.append(copy.deepcopy(mask))
        return client_masks

    @staticmethod
    def stream_setting_config(network=None, security=None,
                              network_setting=None, tls_settings=None,
                              sockopt=None) -> dict:

        streamSettings = {"network": network}

        if security and security != "none":
            streamSettings["security"] = security
            streamSettings[f"{security}Settings"] = tls_settings

        if network and network_setting:
            streamSettings[f"{network}Settings"] = network_setting

        if sockopt:
            streamSettings['sockopt'] = sockopt

        return streamSettings

    @staticmethod
    def vmess_config(address=None, port=None, id=None, email="user") -> dict:
        return {
            "vnext": [
                {
                    "address": address,
                    "port": port,
                    "users": [
                        {
                            "id": id,
                            "alterId": 0,
                            "email": email,
                            "security": "auto"
                        }
                    ],
                }
            ]
        }

    @staticmethod
    def vless_config(address=None, port=None, id=None, flow="", email="user", encryption=None) -> dict:
        return {
            "vnext": [
                {
                    "address": address,
                    "port": port,
                    "users": [
                        {
                            "id": id,
                            "security": "auto",
                            "encryption": encryption or "none",
                            "email": email,
                            "alterId": 0,
                            "flow": flow
                        }
                    ],
                }
            ]
        }

    @staticmethod
    def trojan_config(address=None, port=None, password=None, email="user") -> dict:
        return {
            "servers": [
                {
                    "address": address,
                    "port": port,
                    "password": password,
                    "email": email,
                }
            ]
        }

    @staticmethod
    def shadowsocks_config(address=None, port=None, password=None, method=None, email="user") -> dict:
        return {
            "servers": [
                {
                    "address": address,
                    "port": port,
                    "password": password,
                    "email": email,
                    "method": method,
                    "uot": False,
                }
            ]
        }

    @staticmethod
    def make_fragment(fragment: str) -> dict:
        length, interval, packets = fragment.split(',')
        return {
            "packets": packets,
            "length": length,
            "interval": interval
        }

    @staticmethod
    def make_noises(noises: str) -> list:
        sn = noises.split("&")
        noises_settings = []
        for n in sn:
            try:
                tp, delay = n.split(',')
                _type, packet = tp.split(":")
                noises_settings.append({
                    "type": _type,
                    "packet": packet,
                    "delay": delay
                })
            except ValueError:
                pass

        return noises_settings

    @staticmethod
    def add_fragment_mask(stream_settings: dict, fragment: str) -> None:
        # in-transport rather than a dialerProxy freedom outbound: Happ often
        # can't latency-test an outbound that chains through a dialer
        if not fragment or stream_settings.get("network") in ("kcp", "hysteria"):
            return
        settings = V2rayJsonConfig.make_fragment(fragment)
        settings["delay"] = settings.pop("interval")
        stream_settings.setdefault("finalmask", {}).setdefault("tcp", []).append(
            {"type": "fragment", "settings": settings})

    @staticmethod
    def make_dialer_outbound(noises: str = "") -> Union[dict, None]:
        dialer_settings = {}
        if noises:
            dialer_settings["noises"] = V2rayJsonConfig.make_noises(noises)

        if dialer_settings:
            return {
                "tag": "dialer",
                "protocol": "freedom",
                "settings": dialer_settings
            }

        return None

    def make_stream_setting(self,
                            net='',
                            path='',
                            host='',
                            tls='',
                            sni='',
                            fp='',
                            alpn='',
                            pbk='',
                            sid='',
                            spx='',
                            headers='',
                            ais='',
                            dialer_proxy='',
                            multiMode: bool = False,
                            random_user_agent: bool = False,
                            sc_max_each_post_bytes: int = 1000000,
                            sc_max_concurrent_posts: int = 100,
                            sc_min_posts_interval_ms: int = 30,
                            x_padding_bytes: str = "100-1000",
                            xmux: dict = {},
                            mode: str = "auto",
                            noGRPCHeader: bool = False,
                            heartbeatPeriod: int = 0,
                            keepAlivePeriod: int = 0,
                            downloadSettings: dict = None,
                            xhttp_obfs: dict = None,
                            finalmask_udp: list = None,
                            kcp_settings: dict = None,
                            ) -> dict:

        if net == "ws":
            network_setting = self.ws_config(
                path=path, host=host, random_user_agent=random_user_agent, heartbeatPeriod=heartbeatPeriod)
        elif net == "grpc":
            network_setting = self.grpc_config(
                path=path, host=host, multiMode=multiMode, random_user_agent=random_user_agent)
        elif net in ("h3", "h2", "http"):
            network_setting = self.http_config(
                net=net, path=path, host=host, random_user_agent=random_user_agent)
        elif net == "kcp":
            network_setting = self.kcp_config(
                seed=path, host=host, header=headers,
                finalmask_udp=finalmask_udp, inbound_kcp=kcp_settings)
        elif net in ("tcp", "raw") and tls != "reality":
            network_setting = self.tcp_config(
                headers=headers, path=path, host=host, random_user_agent=random_user_agent)
        elif net == "quic":
            network_setting = self.quic_config(
                path=path, host=host, header=headers)
        elif net == "httpupgrade":
            network_setting = self.httpupgrade_config(
                path=path, host=host, random_user_agent=random_user_agent)
        elif net in ("splithttp", "xhttp"):
            network_setting = self.splithttp_config(path=path, host=host, random_user_agent=random_user_agent,
                                                    sc_max_each_post_bytes=sc_max_each_post_bytes,
                                                    sc_max_concurrent_posts=sc_max_concurrent_posts,
                                                    sc_min_posts_interval_ms=sc_min_posts_interval_ms,
                                                    x_padding_bytes=x_padding_bytes,
                                                    xmux=xmux,
                                                    mode=mode,
                                                    noGRPCHeader=noGRPCHeader,
                                                    keepAlivePeriod=keepAlivePeriod,
                                                    downloadSettings=downloadSettings,
                                                    xhttp_obfs=xhttp_obfs,
                                                    )
        else:
            network_setting = {}

        if tls == "tls":
            tls_settings = self.tls_config(sni=sni, fp=fp, alpn=alpn, ais=ais)
        elif tls == "reality":
            tls_settings = self.reality_config(
                sni=sni, fp=fp, pbk=pbk, sid=sid, spx=spx)
        else:
            tls_settings = None

        if dialer_proxy:
            sockopt = {
                "dialerProxy": dialer_proxy
            }
        else:
            sockopt = None

        stream_settings = self.stream_setting_config(network=net, security=tls,
                                                     network_setting=network_setting,
                                                     tls_settings=tls_settings,
                                                     sockopt=sockopt)
        if net == "kcp" and finalmask_udp:
            stream_settings["finalmask"] = {
                "udp": self.client_finalmask_udp(finalmask_udp, host=host),
            }
        return stream_settings

    @staticmethod
    def hysteria2_outbound(address=None, port=None, auth=None, sni=None, ais=False, obfs_password=None) -> dict:
        """Full outbound for a hysteria2 proxy - shared by add() (the user's
        own inbound) and add_parsed_link() (EXTRA_SUB_LINKS entries).

        Unlike vless/vmess/trojan/shadowsocks, hysteria2's credential lives in
        streamSettings.hysteriaSettings.auth rather than outbound.settings, so
        it can't reuse make_stream_setting()'s generic per-network dispatch.
        TLS (serverName/allowInsecure/fingerprint/alpn) is still the regular
        security:"tls" block - hysteria gets it via Xray's shared
        tls.ConfigFromStreamSettings(), same as any other transport.

        Salamander obfuscation is a separate Finalmask layer in Xray-core,
        not a field of hysteriaSettings itself - see
        streamSettings.finalmask.udp (transport/internet/finalmask, used by
        both the hysteria inbound and its dialer for client-side wrapping).
        """
        stream_settings = {
            **V2rayJsonConfig.stream_setting_config(
                network="hysteria",
                security="tls",
                tls_settings=V2rayJsonConfig.tls_config(sni=sni or None, ais=ais),
            ),
            "hysteriaSettings": {
                "version": 2,
                "auth": auth,
            },
        }
        if obfs_password:
            stream_settings["finalmask"] = {
                "udp": [
                    {"type": "salamander", "settings": {"password": obfs_password}},
                ],
            }

        return {
            "tag": "proxy",
            "protocol": "hysteria",
            "settings": {
                "version": 2,
                "address": address,
                "port": port,
            },
            "streamSettings": stream_settings,
        }

    def add(self, remark: str, address: str, inbound: dict, settings: dict):

        net = inbound['network']
        protocol = inbound['protocol']
        port = inbound['port']
        if isinstance(port, str):
            ports = port.split(',')
            port = int(choice(ports))

        if protocol == 'hysteria2':
            # Credential lives in streamSettings.hysteriaSettings.auth, not
            # outbound.settings like vless/vmess/trojan/shadowsocks, so this
            # can't reuse make_stream_setting()'s generic per-network
            # dispatch below - build it directly instead. No dialer/fragment/
            # noise here either: those are TCP-only tricks, hysteria2 is QUIC/UDP.
            outbound = self.hysteria2_outbound(
                address=address,
                port=port,
                auth=settings['password'],
                sni=inbound.get('sni'),
                ais=bool(inbound.get('ais')),
                obfs_password=inbound.get('obfs_password'),
            )
            self.add_config(remarks=remark, outbounds=[outbound], inbound_tag=inbound.get('tag'))
            return

        tls = (inbound['tls'])
        headers = inbound['header_type']
        fragment = inbound['fragment_setting']
        noise = inbound['noise_setting']
        path = inbound["path"]
        multi_mode = inbound.get("multiMode", False)

        if net in ["grpc", "gun"]:
            if multi_mode:
                path = get_grpc_multi(path)
            else:
                path = get_grpc_gun(path)

        outbound = {
            "tag": "proxy",
            "protocol": protocol
        }

        email = self.username or "user"

        if inbound['protocol'] == 'vmess':
            outbound["settings"] = self.vmess_config(address=address,
                                                     port=port,
                                                     id=settings['id'],
                                                     email=email)

        elif inbound['protocol'] == 'vless':
            if net in ('tcp', 'raw', 'kcp') and headers != 'http' and tls in ('tls', 'reality'):
                flow = settings.get('flow', '')
            else:
                flow = None

            outbound["settings"] = self.vless_config(address=address,
                                                     port=port,
                                                     id=settings['id'],
                                                     flow=flow,
                                                     email=email,
                                                     encryption=inbound.get('encryption'))

        elif inbound['protocol'] == 'trojan':
            outbound["settings"] = self.trojan_config(address=address,
                                                      port=port,
                                                      password=settings['password'],
                                                      email=email)

        elif inbound['protocol'] == 'shadowsocks':
            outbound["settings"] = self.shadowsocks_config(address=address,
                                                           port=port,
                                                           password=settings['password'],
                                                           method=settings['method'],
                                                           email=email)

        outbounds = [outbound]
        dialer_proxy = ''
        extra_outbound = self.make_dialer_outbound(noise)
        if extra_outbound:
            dialer_proxy = extra_outbound['tag']
            outbounds.append(extra_outbound)

        alpn = inbound.get('alpn', None)
        outbound["streamSettings"] = self.make_stream_setting(
            net=net,
            tls=tls,
            sni=inbound['sni'],
            host=inbound['host'],
            path=path,
            alpn=alpn.rsplit(sep=",") if alpn else None,
            fp=inbound.get('fp', ''),
            pbk=inbound.get('pbk', ''),
            sid=inbound.get('sid', ''),
            spx=inbound.get('spx', ''),
            headers=headers,
            ais=inbound.get('ais', ''),
            dialer_proxy=dialer_proxy,
            multiMode=multi_mode,
            random_user_agent=inbound.get('random_user_agent', False),
            sc_max_each_post_bytes=inbound.get('scMaxEachPostBytes', 1000000),
            sc_max_concurrent_posts=inbound.get('scMaxConcurrentPosts', 100),
            sc_min_posts_interval_ms=inbound.get('scMinPostsIntervalMs', 30),
            x_padding_bytes=inbound.get("xPaddingBytes", "100-1000"),
            xmux=inbound.get("xmux", {}),
            mode=inbound.get("mode", "auto"),
            noGRPCHeader=inbound.get("noGRPCHeader", False),
            heartbeatPeriod=inbound.get("heartbeatPeriod", 0),
            keepAlivePeriod=inbound.get("keepAlivePeriod", 0),
            downloadSettings=inbound.get("downloadSettings"),
            xhttp_obfs=inbound.get("xhttp_obfs"),
            finalmask_udp=inbound.get("finalmask_udp"),
            kcp_settings=inbound.get("kcp_settings"),
        )
        self.add_fragment_mask(outbound["streamSettings"], fragment)

        mux_json = json.loads(self.mux_template)
        mux_config = mux_json["v2ray"]

        if inbound.get('mux_enable', False):
            outbound["mux"] = mux_config
            outbound["mux"]["enabled"] = True
            # every new XDNS session costs a handshake over DNS, so let
            # Xray's own default (128 since v26.11.9) pack more streams
            # into one instead of the template's concurrency
            if any(m.get("type") == "xdns" for m in inbound.get("finalmask_udp") or []):
                outbound["mux"].pop("concurrency", None)

        self.add_config(remarks=remark, outbounds=outbounds, inbound_tag=inbound.get('tag'))

    def add_parsed_link(self, parsed: dict, fragment: str = "", noises: str = "") -> None:
        """Add one already-parsed EXTRA_SUB_LINKS entry (see
        app.subscription.link_parser.parse_share_link) as a full outbound,
        appended as its own config after the user's own configs. Reuses the
        same builders as `add()` so a v2ray-json client (Happ, Streisand,
        v2rayNG) gets a real, connectable proxy for it - that format can't
        carry a raw share link the way the plain v2ray format can.
        """
        protocol = parsed.get("protocol")
        address = parsed["address"]
        port = parsed["port"]
        credential = parsed["credential"]
        remark = parsed.get("remark") or address
        params = parsed.get("params") or {}

        if protocol == "vless":
            net = params.get("type") or "tcp"
            tls = params.get("security") or "none"
            flow = params.get("flow", "") if (tls in ("tls", "reality") and net in ("tcp", "raw")) else ""

            outbound = {
                "tag": "proxy",
                "protocol": "vless",
                "settings": self.vless_config(address=address, port=port, id=credential, flow=flow,
                                              encryption=params.get("encryption")),
            }

            alpn = params.get("alpn")
            outbound["streamSettings"] = self.make_stream_setting(
                net=net,
                path=params.get("path", ""),
                host=params.get("host", ""),
                tls=tls,
                sni=params.get("sni", ""),
                fp=params.get("fp", ""),
                alpn=alpn.split(",") if alpn else None,
                pbk=params.get("pbk", ""),
                sid=params.get("sid", ""),
                spx=params.get("spx", ""),
                mode=params.get("mode", "auto"),
            )

            # XHTTP links carry their tuning (xmux, padding obfuscation,
            # session/seq placement, uplink method...) as a JSON `extra`;
            # use it verbatim instead of the panel's defaults, the server
            # behind the link is configured to match it
            xhttp_settings = outbound["streamSettings"].get(f"{net}Settings")
            if net in ("xhttp", "splithttp") and xhttp_settings is not None and params.get("extra"):
                try:
                    extra = json.loads(params["extra"])
                except ValueError:
                    extra = None
                if isinstance(extra, dict):
                    xhttp_settings["extra"] = extra

            # `fm` is the link's streamSettings.finalmask (e.g. a TLS
            # ClientHello fragment), also carried as JSON; keep it verbatim
            if params.get("fm"):
                try:
                    finalmask = json.loads(params["fm"])
                except ValueError:
                    finalmask = None
                if isinstance(finalmask, dict):
                    outbound["streamSettings"]["finalmask"] = finalmask

        elif protocol == "hysteria2":
            outbound = self.hysteria2_outbound(
                address=address,
                port=port,
                auth=credential,
                sni=params.get("sni"),
                ais=params.get("insecure") in ("1", "true", "True"),
                obfs_password=parsed.get("obfs_password"),
            )

        else:
            return

        # certificate checks from the link: `vcn` names to verify the peer
        # certificate against (instead of the SNI), `pcs` pinned SHA256 hashes
        tls_settings = outbound["streamSettings"].get("tlsSettings")
        if tls_settings is not None:
            if params.get("vcn"):
                tls_settings["verifyPeerCertByName"] = params["vcn"]
            if params.get("pcs"):
                tls_settings["pinnedPeerCertSha256"] = params["pcs"]

        outbounds = [outbound]
        self.add_fragment_mask(outbound["streamSettings"], fragment)
        extra_outbound = self.make_dialer_outbound(noises)
        if extra_outbound:
            outbound["streamSettings"]["sockopt"] = {"dialerProxy": extra_outbound["tag"]}
            outbounds.append(extra_outbound)

        self.add_config(remarks=remark, outbounds=outbounds)
