<p align="center">
  <a href="https://github.com/gozargah/marzban" target="_blank" rel="noopener noreferrer">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/logo-dark.png">
      <img width="160" height="160" src="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/logo-light.png">
    </picture>
  </a>
</p>

<h1 align="center"/>Marzban</h1>

<p align="center">
    Unified GUI Censorship Resistant Solution Powered by <a href="https://github.com/XTLS/Xray-core">Xray</a>
</p>

<br/>
<p align="center">
    <a href="https://github.com/blzr0/Marzban/actions/workflows/build.yml" target="_blank">
        <img src="https://img.shields.io/github/actions/workflow/status/blzr0/marzban/build.yml?style=flat-square" />
    </a>
    <a href="https://github.com/blzr0/Marzban/pkgs/container/marzban" target="_blank">
        <img src="https://img.shields.io/badge/ghcr.io-blzr0%2Fmarzban-blue?style=flat-square&logo=docker" />
    </a>
    <a href="#">
        <img src="https://img.shields.io/github/license/blzr0/Marzban?style=flat-square" />
    </a>
    <a href="#">
        <img src="https://img.shields.io/github/stars/blzr0/Marzban?style=social" />
    </a>
</p>

<p align="center">
 <a href="./README.md">
 English
 </a>
 /
 <a href="./README-fa.md">
 فارسی
 </a>
  /
  <a href="./README-zh-cn.md">
 简体中文
 </a>
   /
  <a href="./README-ru.md">
 Русский
 </a>
</p>

<p align="center">
  <a href="https://github.com/gozargah/marzban" target="_blank" rel="noopener noreferrer" >
    <img src="https://github.com/Gozargah/Marzban-docs/raw/master/screenshots/preview.png" alt="Marzban screenshots" width="600" height="auto">
  </a>
</p>

## Table of Contents

- [Overview](#overview)
  - [Why using Marzban?](#why-using-marzban)
    - [Features](#features)
- [Installation guide](#installation-guide)
- [Configuration](#configuration)
  - [Hysteria2 support](#hysteria2-support)
  - [Auto server (leastPing)](#auto-server-leastping)
  - [HWID device limit and subscription logs](#hwid-device-limit-and-subscription-logs)
  - [Geo files (routing data)](#geo-files-routing-data)
- [Documentation](#documentation)
- [API](#api)
- [Backup](#backup)
- [Telegram Bot](#telegram-bot)
- [Marzban CLI](#marzban-cli)
- [Marzban Node](#marzban-node)
- [Webhook notifications](#webhook-notifications)
- [Donation](#donation)
- [License](#license)
- [Contributors](#contributors)

# Overview

Marzban (the Persian word for "border guard" - pronounced /mærz'ban/) is a proxy management tool that provides a simple and easy-to-use user interface for managing hundreds of proxy accounts powered by [Xray-core](https://github.com/XTLS/Xray-core) and built using Python and Reactjs.

## Why using Marzban?

Marzban is user-friendly, feature-rich and reliable. It lets you to create different proxies for your users without any complicated configuration. Using its built-in web UI, you are able to monitor, modify and limit users.

### Features

- Built-in **Web UI**
- Fully **REST API** backend
- [**Multiple Nodes**](#marzban-node) support (for infrastructure distribution & scalability)
- Supports protocols **Vmess**, **VLESS**, **Trojan**, **Shadowsocks** and **Hysteria2**
- **Multi-protocol** for a single user
- **Multi-user** on a single inbound
- **Multi-inbound** on a **single port** (fallbacks support)
- **Traffic** and **expiry date** limitations
- **Periodic** traffic limit (e.g. daily, weekly, etc.)
- **Subscription link** compatible with **V2ray** _(such as V2RayNG, SingBox, Nekoray, etc.)_, **Clash** and **ClashMeta**
- Automated **Share link** and **QRcode** generator
- System monitoring and **traffic statistics**
- Customizable xray configuration
- **TLS** and **REALITY** support
- Integrated **Telegram Bot**
- Integrated **Command Line Interface (CLI)**
- **Multi-language**
- **Multi-admin** support (WIP)

# Installation guide

Run the following command to install Marzban with SQLite database:

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install
```

Run the following command to install Marzban with MySQL database:

```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install --database mysql
```

Run the following command to install Marzban with MariaDB database:
```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install --database mariadb
```

Once the installation is complete:

- You will see the logs that you can stop watching them by closing the terminal or pressing `Ctrl+C`
- The Marzban files will be located at `/opt/marzban`
- The configuration file can be found at `/opt/marzban/.env` (refer to [configurations](#configuration) section to see variables)
- The data files will be placed at `/var/lib/marzban`
- For security reasons, the Marzban dashboard is not accessible via IP address. Therefore, you must [obtain SSL certificate](https://gozargah.github.io/marzban/en/examples/issue-ssl-certificate) and access your Marzban dashboard by opening a web browser and navigating to `https://YOUR_DOMAIN:8000/dashboard/` (replace YOUR_DOMAIN with your actual domain)
- You can also use SSH port forwarding to access the Marzban dashboard locally without a domain. Replace `user@serverip` with your actual SSH username and server IP and Run the command below:

```bash
ssh -L 8000:localhost:8000 user@serverip
```

Finally, you can enter the following link in your browser to access your Marzban dashboard:

http://localhost:8000/dashboard/

You will lose access to the dashboard as soon as you close the SSH terminal. Therefore, this method is recommended only for testing purposes.

Next, you need to create a sudo admin for logging into the Marzban dashboard by the following command

```bash
marzban cli admin create --sudo
```

That's it! You can login to your dashboard using these credentials

To see the help message of the Marzban script, run the following command

```bash
marzban --help
```

If you are eager to run the project using the source code, check the section below
<details markdown="1">
<summary><h3>Manual install (advanced)</h3></summary>

Install xray on your machine

You can install it using [Xray-install](https://github.com/XTLS/Xray-install)

```bash
bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install
```

Clone this project and install the dependencies (you need Python >= 3.8)

```bash
git clone https://github.com/blzr0/Marzban.git
cd Marzban
wget -qO- https://bootstrap.pypa.io/get-pip.py | python3 -
python3 -m pip install -r requirements.txt
```

Alternatively, to have an isolated environment you can use [Python Virtualenv](https://pypi.org/project/virtualenv/)

Then run the following command to run the database migration scripts

```bash
alembic upgrade head
```

If you want to use `marzban-cli`, you should link it to a file in your `$PATH`, make it executable, and install the auto-completion:

```bash
sudo ln -s $(pwd)/marzban-cli.py /usr/bin/marzban-cli
sudo chmod +x /usr/bin/marzban-cli
marzban-cli completion install
```

Now it's time to configuration

Make a copy of `.env.example` file, take a look and edit it using a text editor like `nano`.

You probably like to modify the admin credentials.

```bash
cp .env.example .env
nano .env
```

> Check [configurations](#configuration) section for more information

Eventually, launch the application using command below

```bash
python3 main.py
```

To launch with linux systemctl (copy marzban.service file to `/var/lib/marzban/marzban.service`)

```
systemctl enable /var/lib/marzban/marzban.service
systemctl start marzban
```

To use with nginx

```
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name  example.com;

    ssl_certificate      /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key  /etc/letsencrypt/live/example.com/privkey.pem;

    location ~* /(dashboard|statics|sub|api|docs|redoc|openapi.json) {
        proxy_pass http://0.0.0.0:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # xray-core ws-path: /
    # client ws-path: /marzban/me/2087
    #
    # All traffic is proxed through port 443, and send to the xray port(2087, 2088 etc.).
    # The '/marzban' in location regex path can changed any characters by yourself.
    #
    # /${path}/${username}/${xray-port}
    location ~* /marzban/.+/(.+)$ {
        proxy_redirect off;
        proxy_pass http://127.0.0.1:$1/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

or

```
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name  marzban.example.com;

    ssl_certificate      /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key  /etc/letsencrypt/live/example.com/privkey.pem;

    location / {
        proxy_pass http://0.0.0.0:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

By default the app will be run on `http://localhost:8000/dashboard`. You can configure it using changing the `UVICORN_HOST` and `UVICORN_PORT` environment variables.
</details>

# Configuration

> You can set settings below using environment variables or placing them in `.env` file.

| Variable                                 | Description                                                                                                              |
| ---------------------------------------- |--------------------------------------------------------------------------------------------------------------------------|
| SUDO_USERNAME                            | Superuser's username                                                                                                     |
| SUDO_PASSWORD                            | Superuser's password                                                                                                     |
| SQLALCHEMY_DATABASE_URL                  | Database URL ([SQLAlchemy's docs](https://docs.sqlalchemy.org/en/20/core/engines.html#database-urls))                    |
| UVICORN_HOST                             | Bind application to this host (default: `0.0.0.0`)                                                                       |
| UVICORN_PORT                             | Bind application to this port (default: `8000`)                                                                          |
| UVICORN_UDS                              | Bind application to a UNIX domain socket                                                                                 |
| UVICORN_SSL_CERTFILE                     | SSL certificate file to have application on https                                                                        |
| UVICORN_SSL_KEYFILE                      | SSL key file to have application on https                                                                                |
| UVICORN_SSL_CA_TYPE                      | Type of authority SSL certificate. Use `private` for testing self-signed CA (default: `public`)                          |
| DASHBOARD_TITLE                          | Name in the browser tab and of the installed web app (default: `Marzban`)                                                 |
| XRAY_JSON                                | Path of Xray's json config file (default: `xray_config.json`)                                                            |
| XRAY_EXECUTABLE_PATH                     | Path of Xray binary (default: `/usr/local/bin/xray`)                                                                     |
| XRAY_ASSETS_PATH                         | Path of Xray assets (default: `/usr/local/share/xray`)                                                                   |
| XRAY_SUBSCRIPTION_URL_PREFIX             | Prefix of subscription URLs                                                                                              |
| XRAY_FALLBACKS_INBOUND_TAG               | Tag of the inbound that includes fallbacks, needed in the case you're using fallbacks                                    |
| XRAY_EXCLUDE_INBOUND_TAGS                | Tags of the inbounds that shouldn't be managed and included in links by application                                      |
| INBOUNDS                                 | Master-only: comma-separated inbound tags the local Xray process should bind to; nodes are unaffected and always receive the full config via their own `INBOUNDS` (default: no filtering) |
| CUSTOM_TEMPLATES_DIRECTORY               | Customized templates directory (default: `app/templates`)                                                                |
| CLASH_SUBSCRIPTION_TEMPLATE              | The template that will be used for generating clash configs (default: `clash/default.yml`)                               |
| SUBSCRIPTION_PAGE_TEMPLATE               | The template used for generating subscription info page (default: `subscription/index.html`)                             |
| HOME_PAGE_TEMPLATE                       | Decoy page template (default: `home/index.html`)                                                                         |
| TELEGRAM_API_TOKEN                       | Telegram bot API token  (get token from [@botfather](https://t.me/botfather))                                            |
| TELEGRAM_ADMIN_ID                        | Numeric Telegram ID of admin (use [@userinfobot](https://t.me/userinfobot) to found your ID)                             |
| TELEGRAM_PROXY_URL                       | Run Telegram Bot over proxy                                                                                              |
| JWT_ACCESS_TOKEN_EXPIRE_MINUTES          | Expire time for the Access Tokens in minutes, `0` considered as infinite (default: `1440`)                               |
| DOCS                                     | Whether API documents should be available on `/docs` and `/redoc` or not (default: `False`)                              |
| DEBUG                                    | Debug mode for development (default: `False`)                                                                            |
| WEBHOOK_ADDRESS                          | Webhook address to send notifications to. Webhook notifications will be sent if this value was set.                      |
| WEBHOOK_SECRET                           | Webhook secret will be sent with each request as `x-webhook-secret` in the header (default: `None`)                      |
| NUMBER_OF_RECURRENT_NOTIFICATIONS        | How many times to retry if an error detected in sending a notification (default: `3`)                                    |
| RECURRENT_NOTIFICATIONS_TIMEOUT          | Timeout between each retry if an error detected in sending a notification in seconds (default: `180`)                    |
| NOTIFY_REACHED_USAGE_PERCENT             | At which percentage of usage to send the warning notification (default: `80`)                                            |
| NOTIFY_DAYS_LEFT                         | When to send warning notifaction about expiration (default: `3`)                                                         |
| USERS_AUTODELETE_DAYS                    | Delete expired (and optionally limited users) after this many days (Negative values disable this feature, default: `-1`) |
| USER_AUTODELETE_INCLUDE_LIMITED_ACCOUNTS | Whether to include limited accounts in the auto-delete feature (default: `False`)                                        |
| USE_CUSTOM_JSON_DEFAULT                  | Enable custom JSON config for ALL supported clients (default: `False`)                                                   |
| USE_CUSTOM_JSON_FOR_V2RAYNG              | Enable custom JSON config only for V2rayNG (default: `False`)                                                            |
| USE_CUSTOM_JSON_FOR_STREISAND            | Enable custom JSON config only for Streisand (default: `False`)                                                          |
| USE_CUSTOM_JSON_FOR_V2RAYN               | Enable custom JSON config only for V2rayN (default: `False`)                                                             |
| USE_CUSTOM_JSON_FOR_HAPP                 | Enable custom JSON config only for Happ (default: `False`)                                                               |
| USE_CUSTOM_JSON_FOR_INCY                 | Enable custom JSON config only for INCY (default: `False`)                                                               |
| SUB_PROFILE_TITLE                        | Base text used for the subscription `profile-title` header, shown before the emoji and username (default: `Subscription`) |
| SUB_PROFILE_TITLE_EMOJI                  | Emoji shown next to the subscription profile title (default: `🪨`)                                                       |
| SUB_SUPPORT_URL                          | Support URL sent in the subscription's `support-url` header (default: `https://t.me/`)                                   |
| SUB_UPDATE_INTERVAL                      | Subscription update interval advertised in the `profile-update-interval` header, in hours (default: `12`)                |
| SUB_ANNOUNCE                             | Announce message sent in the subscription's `announce` header, if set                                                    |
| EXPIRED_SUB_ENABLED                      | Serve a stub subscription instead of real configs once a user is expired/limited (default: `False`)                      |
| EXPIRED_SUB_LINK                         | Link to redirect expired/limited users' subscription requests to (required if `EXPIRED_SUB_ENABLED` is set)              |
| EXPIRED_SUB_TITLES                       | Pipe (`\|`)-separated messages shown to expired/limited users in place of their real configs                             |
| EXPIRED_SUB_SUPPORT_URL                  | Support URL shown to expired/limited users (falls back to `SUB_SUPPORT_URL` if unset)                                    |
| EXPIRED_SUB_UPDATE_INTERVAL              | Subscription update interval advertised to expired/limited users, in hours (default: `1`)                                |
| EXPIRED_SUB_ANNOUNCE                     | Announce header sent along with the stub subscription for expired/limited users                                         |
| DELETED_SUB_ENABLED                      | Serve a stub subscription instead of 404 for a signature-valid token whose user no longer exists (default: `False`)      |
| DELETED_SUB_LINK                         | Link used to build the stub links shown to deleted users (required, along with `DELETED_SUB_TITLES`, for `DELETED_SUB_ENABLED` to take effect) |
| DELETED_SUB_TITLES                       | Pipe (`\|`)-separated messages shown to deleted users in place of real configs                                            |
| DELETED_SUB_SUPPORT_URL                  | Support URL shown to deleted users (falls back to `SUB_SUPPORT_URL` if unset)                                            |
| DELETED_SUB_UPDATE_INTERVAL              | Subscription update interval advertised to deleted users, in hours (default: `12`)                                       |
| DELETED_SUB_ANNOUNCE                     | Announce header sent along with the stub subscription for deleted users                                                  |
| REVOKED_SUB_ENABLED                      | Serve a stub subscription instead of a real config for a signature-valid token whose link was revoked, while the user still exists (default: `False`) |
| REVOKED_SUB_LINK                         | Link used to build the stub links shown for revoked subscription links (required, along with `REVOKED_SUB_TITLES`, for `REVOKED_SUB_ENABLED` to take effect) |
| REVOKED_SUB_TITLES                       | Pipe (`\|`)-separated messages shown in place of real configs for revoked links                                          |
| REVOKED_SUB_SUPPORT_URL                  | Support URL shown for revoked links (falls back to `SUB_SUPPORT_URL` if unset)                                           |
| REVOKED_SUB_UPDATE_INTERVAL              | Subscription update interval advertised for revoked links, in hours (default: `12`)                                      |
| REVOKED_SUB_ANNOUNCE                     | Announce header sent along with the stub subscription for revoked links                                                  |
| TRUSTED_PROXIES                          | Comma-separated IPs/networks of your reverse proxies; only their `X-Real-IP` / `X-Forwarded-For` / `X-Forwarded-Host` are trusted for the client IP and domain (default: `127.0.0.1,::1`) |
| HWID_STRICT_MODE                         | For users with a device limit, also refuse clients that send no `x-hwid` header (default: `False`) |
| HWID_LIMIT_SUB_LINK                      | Link for the stub served when the device limit is hit (falls back to `REVOKED_SUB_LINK`, `EXPIRED_SUB_LINK`, `DELETED_SUB_LINK`, then a dead placeholder) |
| HWID_LIMIT_SUB_TITLES                    | `\|`-separated messages shown instead of the config when the device limit is hit |
| HWID_MISSING_SUB_TITLES                  | `\|`-separated messages shown in strict mode to clients without `x-hwid` |
| HWID_LIMIT_SUB_SUPPORT_URL               | Support link for the device limit stub (falls back to `SUB_SUPPORT_URL`) |
| HWID_LIMIT_SUB_UPDATE_INTERVAL           | Subscription update interval in hours announced with the device limit stub (default: `1`) |
| HWID_LIMIT_SUB_ANNOUNCE                  | Announce header sent with the device limit stub |
| SUB_LOG_RETENTION_DAYS                   | Days to keep subscription logs, `0` keeps them forever (default: `30`) |
| EXTRA_SUB_ENABLED                        | Append extra links to the end of v2ray-format subscriptions for active users (default: `False`)                          |
| EXTRA_SUB_LINKS                          | Pipe (`\|`)-separated links appended to the end of active users' v2ray subscriptions                                    |
| EXTRA_SUB_REQUIRED_INBOUND               | Comma-separated inbound tags required for a user to receive `EXTRA_SUB_LINKS`; empty means all active users get them     |
| AUTO_SERVER_ENABLED                      | Add "⚡ AUTO" profiles to v2ray-json subscriptions: the client picks the server with the lowest ping (default: `False`)    |
| AUTO_SERVER_GROUPS                       | Explicit AUTO groups: `Name=TAG1,TAG2;Name2=TAG3`; empty means one automatic group per protocol/transport/security       |
| AUTO_SERVER_ALL_REMARK                   | Name of an extra AUTO profile built from all servers; empty means it isn't built                                          |
| AUTO_SERVER_EXCLUDE_PROTOCOLS            | Comma-separated outbound protocols left out of the all-servers profile, e.g. `hysteria`                                   |
| AUTO_SERVER_PROBE_INTERVAL               | How often the client pings each server of an AUTO profile (default: `1m`)                                                 |

> Sudo admins can change `DASHBOARD_TITLE`, `SUB_PROFILE_TITLE`, `SUB_PROFILE_TITLE_EMOJI`, `SUB_SUPPORT_URL`, `SUB_UPDATE_INTERVAL`, `SUB_ANNOUNCE`, the `EXPIRED_SUB_*`, `DELETED_SUB_*` and `REVOKED_SUB_*` stubs, `USE_CUSTOM_JSON_*`, `XHTTP_MODE_IOS`, the extra links (`EXTRA_SUB_*`) and the AUTO profiles (`AUTO_SERVER_*`) in the dashboard (menu → Settings). A value saved there takes priority over `.env` and applies at once; **Reset** goes back to the `.env` value. Extra links can be reordered and switched off there without deleting them; the `.env` format doesn't change.

> `EXTRA_SUB_LINKS` and every `*_SUB_LINK`/`*_SUB_TITLES` value must be wrapped in quotes in `.env`, e.g. `EXTRA_SUB_LINKS="vless://...#remark|vless://...#remark"`: a bare `#` starts a `.env` comment and truncates the rest of the line, and share links routinely contain `#remark` and `&param=value`.
>
> The server name after `#` can be written as-is - Cyrillic, spaces and emoji included, e.g. `#🇩🇪 Germany #2`; percent-encoded names work too. Only `|` can't be used in a name, since it separates the links.
>
> `EXTRA_SUB_LINKS` is only appended to the flat **v2ray** and **v2ray-json** subscription formats, and only for users whose status is `active` (not `on_hold`/`expired`/`limited`/`disabled`). Clash, Clash-Meta, sing-box and Outline subscriptions never include it, since those formats are built from parsed proxy objects rather than raw links.
>
> The subscription page template gets a `show_keys` variable: `True` when the URL has a `key` query parameter (`/sub/TOKEN?key=1`, `?key`). When the page template comes from `CUSTOM_TEMPLATES_DIRECTORY` and `show_keys` is `False`, the template gets the user with empty `user.links` and `user.proxies`, so no keys reach the HTML. The stock template keeps showing links as before. The HTML page is served with `Cache-Control: no-store` and `Referrer-Policy: no-referrer`.
>
> Stub subscriptions (`EXPIRED_SUB_*`, `DELETED_SUB_*`, `REVOKED_SUB_*`) are served in the client's own format - v2ray-json, Clash Meta/Mihomo or sing-box - when the stub link is a `vless://` or `hysteria2://` link that format supports; otherwise, and for every other client, as the flat v2ray link list.

## Hysteria2 support

Marzban can manage native **Hysteria2** inbounds, generating and rotating a per-user password the same way it does for other protocols. A few things to know:

- Requires an Xray-core build with native Hysteria2 support; use a recent release - early Hysteria2 releases had UDP/datagram interop issues with real clients.
- Only works with a real TLS certificate - **REALITY is not supported** for this protocol (it's QUIC-based, REALITY's TCP handshake mimicry doesn't apply).
- The inbound listens on **UDP**, not TCP - open/forward the port accordingly.

Minimal inbound example for `xray_config.json`:

```json
{
  "tag": "HYSTERIA2",
  "listen": "0.0.0.0",
  "port": 443,
  "protocol": "hysteria",
  "settings": { "version": 2, "clients": [] },
  "streamSettings": {
    "network": "hysteria",
    "security": "tls",
    "hysteriaSettings": { "version": 2 },
    "tlsSettings": {
      "certificates": [
        { "certificateFile": "/var/lib/marzban/certs/fullchain.pem", "keyFile": "/var/lib/marzban/certs/key.pem" }
      ]
    }
  }
}
```

### Salamander obfuscation

In Xray, Hysteria2's Salamander obfuscation is a separate **Finalmask** UDP layer, not part of `hysteriaSettings`. An `"obfs"` block inside `hysteriaSettings` (the format of the standalone Hysteria server and sing-box) is silently ignored by Xray, leaving the inbound unobfuscated. Put it in `streamSettings.finalmask` instead:

```json
"streamSettings": {
  "network": "hysteria",
  "security": "tls",
  "finalmask": {
    "udp": [{ "type": "salamander", "settings": { "password": "RANDOM_PASSWORD" } }]
  },
  "hysteriaSettings": { "version": 2 },
  "tlsSettings": { ... }
}
```

Marzban picks the password up from there and adds it to every subscription format that supports Hysteria2: share links (`obfs=salamander&obfs-password=...`), v2ray-json, Clash Meta and sing-box. `hysteria2://` links in `EXTRA_SUB_LINKS` may carry `obfs=salamander&obfs-password=...` as well; links with any other obfs type are skipped.

## Auto server (leastPing)

With `AUTO_SERVER_ENABLED=True`, the **v2ray-json** subscription gets extra "⚡ AUTO" profiles at the top of the list. Each one is a full Xray config holding several of the user's servers plus an `observatory` that pings them (`https://www.gstatic.com/generate_204`, every `AUTO_SERVER_PROBE_INTERVAL`) and a `leastPing` balancer: the client's own Xray-core sends new connections through the server with the lowest ping and skips servers whose probe fails. Nothing changes on the panel, nodes or `xray_config.json`, and the regular per-server profiles stay as they are.

- Only clients that receive the v2ray-json subscription get these profiles (see `USE_CUSTOM_JSON_*`); other formats are unchanged.
- The balancer re-picks on every probe, so when pings are close new connections may move between servers (and countries). Connections that are already open stay where they are.
- Rules from your v2ray template are kept in order; a rule that sends traffic to `proxy` goes to the balancer instead, and all remaining traffic goes to the balancer as the last rule.
- A group with fewer than two of the user's servers isn't shown. `EXTRA_SUB_LINKS` never join AUTO profiles.

Without `AUTO_SERVER_GROUPS` there is one group per server type, e.g. `⚡ AUTO VLESS XHTTP Reality`, `⚡ AUTO HY2`. To set groups yourself, list inbound tags (tags may contain spaces, only commas separate them); an inbound can be in several groups, inbounds not listed in any group get no AUTO profile:

```env
AUTO_SERVER_ENABLED=True
AUTO_SERVER_GROUPS="⚡ AUTO XHTTP=XHTTP_REALITY_1,XHTTP_REALITY_2;⚡ AUTO Reality=VLESS_TCP_REALITY;⚡ AUTO HY2=HYSTERIA2"
AUTO_SERVER_ALL_REMARK="⚡ AUTO"
AUTO_SERVER_EXCLUDE_PROTOCOLS=hysteria
```

Wrap `AUTO_SERVER_GROUPS` and `AUTO_SERVER_ALL_REMARK` in quotes in `.env`.

> If an AUTO profile contains a Hysteria2 server and the client's Xray-core has no `hysteria` outbound, the client fails to start that whole profile, not just the one server. Keep Hysteria2 in its own group and exclude it from the all-servers profile with `AUTO_SERVER_EXCLUDE_PROTOCOLS=hysteria`.

## HWID device limit and subscription logs

Each user has a **device limit** (`hwid_limit`, set in the user dialog; `0` = unlimited, the default). Devices are told apart by the `x-hwid` header that Happ, v2RayTun and other clients send with the subscription request, along with `x-device-os`, `x-ver-os` and `x-device-model`.

- A device is bound on its first successful fetch. Bound devices always pass; a new one over the limit gets a stub subscription (`HWID_LIMIT_SUB_*`) instead of the config, so the user sees the reason in the app. Unbind devices in the user dialog to free slots.
- Clients without `x-hwid` (v2rayN, Clash, Streisand...) pass by default. With `HWID_STRICT_MODE=True` users with a limit can't fetch from them (stub `HWID_MISSING_SUB_TITLES`).
- The header is set by the client, so the limit stops sharing a link among friends, not someone determined to get around it.

Every fetch of `/sub/{token}/` (not the HTML page) and `/sub/{token}/{client_type}` is logged: status (`ok`, `hwid_limit_exceeded`, `hwid_missing`, `expired`, `revoked`), device, user agent, IP, the domain the client used and the path with the token cut to 8 characters. Repeats of the same device/client/domain/path/status bump a counter instead of adding rows; rows are kept `SUB_LOG_RETENTION_DAYS` days. Behind a reverse proxy on another host, add its IP to `TRUSTED_PROXIES` to log real client IPs. See the logs in the header menu → **Subscription logs**, or via `GET /api/subscription-logs`.

## Geo files (routing data)

This fork's Docker image replaces Xray's default `geoip.dat`/`geosite.dat` with the [`runetfreedom/russia-v2ray-rules-dat`](https://github.com/runetfreedom/russia-v2ray-rules-dat) set at build time (falling back to the upstream XTLS files if the download fails), installed into `/usr/local/share/xray`.

If you run [Marzban-node](#marzban-node), set `XRAY_ASSETS_PATH` explicitly on each node - nodes don't automatically inherit the main panel's geo files, and without it they'll fall back to whatever their own image ships.


# Documentation

The [Marzban Documentation](https://gozargah.github.io/marzban) provides all the essential guides to get you started, available in three languages: Farsi, English, and Russian. This documentation requires significant effort to cover all aspects of the project comprehensively. We welcome and appreciate your contributions to help us improve it. You can contribute on this [GitHub repository](https://github.com/Gozargah/gozargah.github.io).


# API

Marzban provides a REST API that enables developers to interact with Marzban services programmatically. To view the API documentation in Swagger UI or ReDoc, set the configuration variable `DOCS=True` and navigate to the `/docs` and `/redoc`.


# Backup

It's always a good idea to backup your Marzban files regularly to prevent data loss in case of system failures or accidental deletion. Here are the steps to backup Marzban:

1. By default, all Marzban important files are saved in `/var/lib/marzban` (Docker versions). Copy the entire `/var/lib/marzban` directory to a backup location of your choice, such as an external hard drive or cloud storage.
2. Additionally, make sure to backup your env file, which contains your configuration variables, and also, your Xray config file. If you installed Marzban using marzban-scripts (recommended installation approach), the env and other configurations should be inside `/opt/marzban/` directory.

Marzban's backup service efficiently zips all necessary files and sends them to your specified Telegram bot. It supports SQLite, MySQL, and MariaDB databases. One of its key features is automation, allowing you to schedule backups every hour. There are no limitations concerning Telegram's upload limits for bots; if a file exceeds the limit, it will be split and sent in multiple parts. Additionally, you can initiate an immediate backup at any time.

Install the Latest Version of Marzban Command:
```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ install-script
```

Setup the Backup Service:
```bash
marzban backup-service
```

Get an Immediate Backup:
```bash
marzban backup
```

Restore from a Backup (also works on a freshly installed OS; Telegram parts can be passed together and are joined automatically):
```bash
sudo bash -c "$(curl -sL https://github.com/blzr0/Marzban-scripts/raw/master/marzban.sh)" @ restore /root/backup.tar.gz
marzban restore backup_part_aa.tar.gz backup_part_ab.tar.gz
```
The restore puts back `/opt/marzban` (`.env`, `docker-compose.yml`), `/var/lib/marzban` and the database, then starts Marzban. Xray core binaries are not part of backups, so if you used a custom core you will be offered to install it again (or run `marzban core-update` later).

By following these steps, you can ensure that you have a backup of all your Marzban files and data, as well as your configuration variables and Xray configuration, in case you need to restore them in the future. Remember to update your backups regularly to keep them up-to-date.

# Telegram Bot

Marzban comes with an integrated Telegram bot that can handle server management, user creation and removal, and send notifications. This bot can be easily enabled by following a few simple steps, and it provides a convenient way to interact with Marzban without having to log in to the server every time.

To enable Telegram Bot:

1. set `TELEGRAM_API_TOKEN` to your bot's API Token
2. set `TELEGRAM_ADMIN_ID` to your Telegram account's numeric ID, you can get your ID from [@userinfobot](https://t.me/userinfobot)

# Marzban CLI

Marzban comes with an integrated CLI named `marzban-cli` which allows administrators to have direct interaction with it.

If you've installed Marzban using easy install script, you can access the cli commands by running

```bash
marzban cli [OPTIONS] COMMAND [ARGS]...
```

For more information, You can read [Marzban CLI's documentation](./cli/README.md).

# Marzban Node

The Marzban project introduces the [Marzban-node](https://github.com/gozargah/marzban-node), which revolutionizes infrastructure distribution. With Marzban-node, you can distribute your infrastructure across multiple locations, unlocking benefits such as redundancy, high availability, scalability, flexibility. Marzban-node empowers users to connect to different servers, offering them the flexibility to choose and connect to multiple servers instead of being limited to only one server.
For more detailed information and installation instructions, please refer to the [Marzban-node official documentation](https://github.com/gozargah/marzban-node)

This fork is meant to be used with its own node, [blzr0/Marzban-node](https://github.com/blzr0/Marzban-node) (`marzban-node.sh` from [blzr0/Marzban-scripts](https://github.com/blzr0/Marzban-scripts) installs it). Together they add:

- **Live Xray status per node** in the dashboard (Nodes → expand a node): whether Xray is actually running, its uptime, API reachability and active inbounds. The node's badge only shows whether the panel can talk to the node; this shows whether Xray on it is alive. Needs Marzban-node v1.0.1+.
- **No needless Xray restarts on nodes.** Restarting the panel, a short network outage between the panel and a node, or a single failed API check no longer restarts Xray on the node (which used to drop every client connection on it). The panel reattaches to the running core and syncs users added, changed or removed in the meantime over the API. Xray is still restarted when the core config itself changes (inbounds, ports, certificates). Needs panel v0.8.36+ **and** node v1.0.2+ - with an older version on either side, the old restart-on-connect behavior stays. Right after upgrading, each node restarts once more: the core it's running was started without the config fingerprint this relies on.

# Webhook notifications

You can set a webhook address and Marzban will send the notifications to that address.

the requests will be sent as a post request to the adress provided by `WEBHOOK_ADDRESS` with `WEBHOOK_SECRET` as `x-webhook-secret` in the headers.

Example request sent from Marzban:

```
Headers:
Host: 0.0.0.0:9000
User-Agent: python-requests/2.28.1
Accept-Encoding: gzip, deflate
Accept: */*
Connection: keep-alive
x-webhook-secret: something-very-very-secret
Content-Length: 107
Content-Type: application/json



Body:
{"username": "marzban_test_user", "action": "user_updated", "enqueued_at": 1680506457.636369, "tries": 0}
```

Different action typs are: `user_created`, `user_updated`, `user_deleted`, `user_limited`, `user_expired`, `user_disabled`, `user_enabled`

# Donation

If you found Marzban useful and would like to support its development, you can make a donation in one of the following crypto networks:

- TRON network (TRC20): `TX8kJoDcowQPBFTYHAJR36GyoUKP1Xwzkb`
- ETH, BNB, MATIC network (ERC20, BEP20): `0xFdc9ad32454FA4fc4733270FCc12ddBFb68b83F7`
- Bitcoin network: `bc1qpys2nefgsjjgae3g3gqy9crsv3h3rm96tlkz0v`
- Dogecoin network: `DJAocBAu8y6LwhDKUktLAyzV8xyoFeHH6R`
- TON network: `EQAVf-7hAXHlF-jmrKE44oBwN7HGQFVBLAtrOsev5K4qR4P8`

Thank you for your support!

# License

Made in [Unknown!] and Published under [AGPL-3.0](./LICENSE).

# Contributors

We ❤️‍🔥 contributors! If you'd like to contribute, please check out our [Contributing Guidelines](CONTRIBUTING.md) and feel free to submit a pull request or open an issue. We also welcome you to join our [Telegram](https://t.me/gozargah_marzban) group for either support or contributing guidance.

Check [open issues](https://github.com/gozargah/marzban/issues) to help the progress of this project.

<p align="center">
Thanks to the all contributors who have helped improve Marzban:
</p>
<p align="center">
<a href="https://github.com/blzr0/Marzban/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=blzr0/Marzban" />
</a>
</p>
<p align="center">
  Made with <a rel="noopener noreferrer" target="_blank" href="https://contrib.rocks">contrib.rocks</a>
</p>
