from decouple import config
from dotenv import load_dotenv

load_dotenv()


SQLALCHEMY_DATABASE_URL = config("SQLALCHEMY_DATABASE_URL", default="sqlite:///db.sqlite3")
SQLALCHEMY_POOL_SIZE = config("SQLALCHEMY_POOL_SIZE", cast=int, default=10)
SQLIALCHEMY_MAX_OVERFLOW = config("SQLIALCHEMY_MAX_OVERFLOW", cast=int, default=30)

UVICORN_HOST = config("UVICORN_HOST", default="0.0.0.0")
UVICORN_PORT = config("UVICORN_PORT", cast=int, default=8000)
UVICORN_UDS = config("UVICORN_UDS", default=None)
UVICORN_SSL_CERTFILE = config("UVICORN_SSL_CERTFILE", default=None)
UVICORN_SSL_KEYFILE = config("UVICORN_SSL_KEYFILE", default=None)
UVICORN_SSL_CA_TYPE = config("UVICORN_SSL_CA_TYPE", default="public").lower()
DASHBOARD_PATH = config("DASHBOARD_PATH", default="/dashboard/")
# shown in the browser tab and as the installed web app's name
DASHBOARD_TITLE = config("DASHBOARD_TITLE", default="Marzban")

DEBUG = config("DEBUG", default=False, cast=bool)
DOCS = config("DOCS", default=False, cast=bool)

ALLOWED_ORIGINS = config("ALLOWED_ORIGINS", default="*").split(",")

VITE_BASE_API = f"http://127.0.0.1:{UVICORN_PORT}/api/" \
    if DEBUG and config("VITE_BASE_API", default="/api/") == "/api/" \
    else config("VITE_BASE_API", default="/api/")

XRAY_JSON = config("XRAY_JSON", default="./xray_config.json")
XRAY_FALLBACKS_INBOUND_TAG = config("XRAY_FALLBACKS_INBOUND_TAG", cast=str, default="") or config(
    "XRAY_FALLBACK_INBOUND_TAG", cast=str, default=""
)
XRAY_EXECUTABLE_PATH = config("XRAY_EXECUTABLE_PATH", default="/usr/local/bin/xray")
XRAY_ASSETS_PATH = config("XRAY_ASSETS_PATH", default="/usr/local/share/xray")
XRAY_EXCLUDE_INBOUND_TAGS = config("XRAY_EXCLUDE_INBOUND_TAGS", default='').split()
INBOUNDS = [
    tag.strip() for tag in config("INBOUNDS", default="").split(",") if tag.strip()
]
XRAY_SUBSCRIPTION_URL_PREFIX = config("XRAY_SUBSCRIPTION_URL_PREFIX", default="").strip("/")
XRAY_SUBSCRIPTION_PATH = config("XRAY_SUBSCRIPTION_PATH", default="sub").strip("/")

TELEGRAM_API_TOKEN = config("TELEGRAM_API_TOKEN", default="")
TELEGRAM_ADMIN_ID = config(
    'TELEGRAM_ADMIN_ID',
    default="",
    cast=lambda v: [int(i) for i in filter(str.isdigit, (s.strip() for s in v.split(',')))]
)
TELEGRAM_PROXY_URL = config("TELEGRAM_PROXY_URL", default="")
TELEGRAM_LOGGER_CHANNEL_ID = config("TELEGRAM_LOGGER_CHANNEL_ID", cast=int, default=0)
TELEGRAM_DEFAULT_VLESS_FLOW = config("TELEGRAM_DEFAULT_VLESS_FLOW", default="")

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = config("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", cast=int, default=1440)

CUSTOM_TEMPLATES_DIRECTORY = config("CUSTOM_TEMPLATES_DIRECTORY", default=None)
SUBSCRIPTION_PAGE_TEMPLATE = config("SUBSCRIPTION_PAGE_TEMPLATE", default="subscription/index.html")
HOME_PAGE_TEMPLATE = config("HOME_PAGE_TEMPLATE", default="home/index.html")

CLASH_SUBSCRIPTION_TEMPLATE = config("CLASH_SUBSCRIPTION_TEMPLATE", default="clash/default.yml")
CLASH_SETTINGS_TEMPLATE = config("CLASH_SETTINGS_TEMPLATE", default="clash/settings.yml")

SINGBOX_SUBSCRIPTION_TEMPLATE = config("SINGBOX_SUBSCRIPTION_TEMPLATE", default="singbox/default.json")
SINGBOX_SETTINGS_TEMPLATE = config("SINGBOX_SETTINGS_TEMPLATE", default="singbox/settings.json")

MUX_TEMPLATE = config("MUX_TEMPLATE", default="mux/default.json")

V2RAY_SUBSCRIPTION_TEMPLATE = config("V2RAY_SUBSCRIPTION_TEMPLATE", default="v2ray/default.json")
V2RAY_SETTINGS_TEMPLATE = config("V2RAY_SETTINGS_TEMPLATE", default="v2ray/settings.json")

USER_AGENT_TEMPLATE = config("USER_AGENT_TEMPLATE", default="user_agent/default.json")
GRPC_USER_AGENT_TEMPLATE = config("GRPC_USER_AGENT_TEMPLATE", default="user_agent/grpc.json")

EXTERNAL_CONFIG = config("EXTERNAL_CONFIG", default="", cast=str)
LOGIN_NOTIFY_WHITE_LIST = [ip.strip() for ip in config("LOGIN_NOTIFY_WHITE_LIST",
                                                       default="", cast=str).split(",") if ip.strip()]

# failed admin logins allowed per IP within LOGIN_BLOCK_MINUTES before that IP
# is locked out for LOGIN_BLOCK_MINUTES; 0 in either turns the limit off
LOGIN_MAX_ATTEMPTS = config("LOGIN_MAX_ATTEMPTS", cast=int, default=5)
LOGIN_BLOCK_MINUTES = config("LOGIN_BLOCK_MINUTES", cast=int, default=15)
# reverse proxies (IPs or networks) whose X-Real-IP / X-Forwarded-For is
# believed for the client IP; requests from anywhere else use the TCP peer
TRUSTED_PROXIES = [p.strip() for p in config("TRUSTED_PROXIES",
                                             default="127.0.0.1,::1", cast=str).split(",") if p.strip()]

USE_CUSTOM_JSON_DEFAULT = config("USE_CUSTOM_JSON_DEFAULT", default=False, cast=bool)
USE_CUSTOM_JSON_FOR_V2RAYN = config("USE_CUSTOM_JSON_FOR_V2RAYN", default=False, cast=bool)
USE_CUSTOM_JSON_FOR_V2RAYNG = config("USE_CUSTOM_JSON_FOR_V2RAYNG", default=False, cast=bool)
USE_CUSTOM_JSON_FOR_STREISAND = config("USE_CUSTOM_JSON_FOR_STREISAND", default=False, cast=bool)
USE_CUSTOM_JSON_FOR_HAPP = config("USE_CUSTOM_JSON_FOR_HAPP", default=False, cast=bool)
USE_CUSTOM_JSON_FOR_INCY = config("USE_CUSTOM_JSON_FOR_INCY", cast=bool, default=False)
USE_CUSTOM_JSON_FOR_DODO = config("USE_CUSTOM_JSON_FOR_DODO", cast=bool, default=False)

# XHTTP mode served to iOS clients instead of the inbound's own (e.g. packet-up,
# when long-lived stream-one connections get dropped there); empty = no override
XHTTP_MODE_IOS = config("XHTTP_MODE_IOS", default="").strip()

NOTIFY_STATUS_CHANGE = config("NOTIFY_STATUS_CHANGE", default=True, cast=bool)
NOTIFY_USER_CREATED = config("NOTIFY_USER_CREATED", default=True, cast=bool)
NOTIFY_USER_UPDATED = config("NOTIFY_USER_UPDATED", default=True, cast=bool)
NOTIFY_USER_DELETED = config("NOTIFY_USER_DELETED", default=True, cast=bool)
NOTIFY_USER_DATA_USED_RESET = config("NOTIFY_USER_DATA_USED_RESET", default=True, cast=bool)
NOTIFY_USER_SUB_REVOKED = config("NOTIFY_USER_SUB_REVOKED", default=True, cast=bool)
NOTIFY_IF_DATA_USAGE_PERCENT_REACHED = config("NOTIFY_IF_DATA_USAGE_PERCENT_REACHED", default=True, cast=bool)
NOTIFY_IF_DAYS_LEFT_REACHED = config("NOTIFY_IF_DAYS_LEFT_REACHED", default=True, cast=bool)
NOTIFY_LOGIN = config("NOTIFY_LOGIN", default=True, cast=bool)

ACTIVE_STATUS_TEXT = config("ACTIVE_STATUS_TEXT", default="Active")
EXPIRED_STATUS_TEXT = config("EXPIRED_STATUS_TEXT", default="Expired")
LIMITED_STATUS_TEXT = config("LIMITED_STATUS_TEXT", default="Limited")
DISABLED_STATUS_TEXT = config("DISABLED_STATUS_TEXT", default="Disabled")
ONHOLD_STATUS_TEXT = config("ONHOLD_STATUS_TEXT", default="On-Hold")

USERS_AUTODELETE_DAYS = config("USERS_AUTODELETE_DAYS", default=-1, cast=int)
USER_AUTODELETE_INCLUDE_LIMITED_ACCOUNTS = config("USER_AUTODELETE_INCLUDE_LIMITED_ACCOUNTS", default=False, cast=bool)


# USERNAME: PASSWORD
SUDOERS = {config("SUDO_USERNAME"): config("SUDO_PASSWORD")} \
    if config("SUDO_USERNAME", default='') and config("SUDO_PASSWORD", default='') \
    else {}


WEBHOOK_ADDRESS = config(
    'WEBHOOK_ADDRESS',
    default="",
    cast=lambda v: [address.strip() for address in v.split(',')] if v else []
)
WEBHOOK_SECRET = config("WEBHOOK_SECRET", default=None)

# recurrent notifications

# timeout between each retry of sending a notification in seconds
RECURRENT_NOTIFICATIONS_TIMEOUT = config("RECURRENT_NOTIFICATIONS_TIMEOUT", default=180, cast=int)
# how many times to try after ok response not recevied after sending a notifications
NUMBER_OF_RECURRENT_NOTIFICATIONS = config("NUMBER_OF_RECURRENT_NOTIFICATIONS", default=3, cast=int)

# sends a notification when the user uses this much of thier data
NOTIFY_REACHED_USAGE_PERCENT = config(
    "NOTIFY_REACHED_USAGE_PERCENT",
    default="80",
    cast=lambda v: [int(p.strip()) for p in v.split(',')] if v else []
)

# sends a notification when there is n days left of their service
NOTIFY_DAYS_LEFT = config(
    "NOTIFY_DAYS_LEFT",
    default="3",
    cast=lambda v: [int(d.strip()) for d in v.split(',')] if v else []
)

DISABLE_RECORDING_NODE_USAGE = config("DISABLE_RECORDING_NODE_USAGE", cast=bool, default=False)

# headers: profile-update-interval, support-url, profile-title, announce
SUB_UPDATE_INTERVAL = config("SUB_UPDATE_INTERVAL", default="12")
SUB_SUPPORT_URL = config("SUB_SUPPORT_URL", default="https://t.me/")
SUB_PROFILE_TITLE = config("SUB_PROFILE_TITLE", default="Subscription")
SUB_PROFILE_TITLE_EMOJI = config("SUB_PROFILE_TITLE_EMOJI", default="🪨")
SUB_ANNOUNCE = config("SUB_ANNOUNCE", default="")

# special subscription for expired/limited users
EXPIRED_SUB_ENABLED = config("EXPIRED_SUB_ENABLED", cast=bool, default=False)
EXPIRED_SUB_LINK = config("EXPIRED_SUB_LINK", default="")
EXPIRED_SUB_TITLES = config(
    "EXPIRED_SUB_TITLES",
    default="⚠️ Подписка истекла|💳 Оплати в боте|📱 Работает только Telegram|🔄 После оплаты - обнови",
)
EXPIRED_SUB_SUPPORT_URL = config("EXPIRED_SUB_SUPPORT_URL", default="")
EXPIRED_SUB_UPDATE_INTERVAL = config("EXPIRED_SUB_UPDATE_INTERVAL", default="1")
EXPIRED_SUB_ANNOUNCE = config("EXPIRED_SUB_ANNOUNCE", default="")

# stub subscription for a signature-valid token whose user no longer exists
DELETED_SUB_ENABLED = config("DELETED_SUB_ENABLED", cast=bool, default=False)
DELETED_SUB_LINK = config("DELETED_SUB_LINK", default="")
DELETED_SUB_TITLES = config("DELETED_SUB_TITLES", default="")
DELETED_SUB_SUPPORT_URL = config("DELETED_SUB_SUPPORT_URL", default="")
DELETED_SUB_UPDATE_INTERVAL = config("DELETED_SUB_UPDATE_INTERVAL", default="12")
DELETED_SUB_ANNOUNCE = config("DELETED_SUB_ANNOUNCE", default="")

# stub subscription for a signature-valid token that was revoked (user still exists)
REVOKED_SUB_ENABLED = config("REVOKED_SUB_ENABLED", cast=bool, default=False)
REVOKED_SUB_LINK = config("REVOKED_SUB_LINK", default="")
REVOKED_SUB_TITLES = config("REVOKED_SUB_TITLES", default="")
REVOKED_SUB_SUPPORT_URL = config("REVOKED_SUB_SUPPORT_URL", default="")
REVOKED_SUB_UPDATE_INTERVAL = config("REVOKED_SUB_UPDATE_INTERVAL", default="12")
REVOKED_SUB_ANNOUNCE = config("REVOKED_SUB_ANNOUNCE", default="")

# HWID device limit (users.hwid_limit > 0). Soft mode lets clients that send no
# x-hwid header (v2rayN, Clash, Streisand...) through; strict mode refuses them.
HWID_STRICT_MODE = config("HWID_STRICT_MODE", cast=bool, default=False)
# stub subscription served instead of the config when the limit is hit; the link
# falls back to the REVOKED/EXPIRED/DELETED stub link, then to a dead placeholder
HWID_LIMIT_SUB_LINK = config("HWID_LIMIT_SUB_LINK", default="")
HWID_LIMIT_SUB_TITLES = config("HWID_LIMIT_SUB_TITLES",
                               default="⚠️ Превышен лимит устройств|💬 Сбросьте устройства через поддержку")
HWID_MISSING_SUB_TITLES = config("HWID_MISSING_SUB_TITLES",
                                 default="⚠️ Приложение не поддерживается|📲 Установите Happ")
HWID_LIMIT_SUB_SUPPORT_URL = config("HWID_LIMIT_SUB_SUPPORT_URL", default="")
HWID_LIMIT_SUB_UPDATE_INTERVAL = config("HWID_LIMIT_SUB_UPDATE_INTERVAL", default="1")
HWID_LIMIT_SUB_ANNOUNCE = config("HWID_LIMIT_SUB_ANNOUNCE", default="")
# subscription log rows untouched for this many days are deleted; 0 keeps them forever
SUB_LOG_RETENTION_DAYS = config("SUB_LOG_RETENTION_DAYS", cast=int, default=30)

# extra links appended to the end of v2ray-format subscriptions for active users
EXTRA_SUB_ENABLED = config("EXTRA_SUB_ENABLED", cast=bool, default=False)
EXTRA_SUB_LINKS = config("EXTRA_SUB_LINKS", default="")
EXTRA_SUB_REQUIRED_INBOUND = config("EXTRA_SUB_REQUIRED_INBOUND", default="")

# "⚡ AUTO" profiles in v2ray-json subscriptions: client-side leastPing balancer over several servers
AUTO_SERVER_ENABLED = config("AUTO_SERVER_ENABLED", cast=bool, default=False)
AUTO_SERVER_GROUPS_RAW = config("AUTO_SERVER_GROUPS", default="")
AUTO_SERVER_ALL_REMARK = config("AUTO_SERVER_ALL_REMARK", default="").strip()
AUTO_SERVER_EXCLUDE_PROTOCOLS = [
    p.strip().lower() for p in config("AUTO_SERVER_EXCLUDE_PROTOCOLS", default="").split(",") if p.strip()
]
AUTO_SERVER_PROBE_INTERVAL = config("AUTO_SERVER_PROBE_INTERVAL", default="1m").strip() or "1m"


def parse_auto_server_groups(raw: str) -> list:
    """"Name=TAG1,TAG2;Name2=TAG3" -> [("Name", ["TAG1", "TAG2"]), ("Name2", ["TAG3"])].
    Tags may contain spaces, so they are split on commas only."""
    groups = []
    for part in raw.split(";"):
        name, sep, tags = part.partition("=")
        name = name.strip()
        tags = [tag.strip() for tag in tags.split(",") if tag.strip()]
        if sep and name and tags:
            groups.append((name, tags))
    return groups


AUTO_SERVER_GROUPS = parse_auto_server_groups(AUTO_SERVER_GROUPS_RAW)

# discord webhook log
DISCORD_WEBHOOK_URL = config("DISCORD_WEBHOOK_URL", default="")


# Interval jobs, all values are in seconds
JOB_CORE_HEALTH_CHECK_INTERVAL = config("JOB_CORE_HEALTH_CHECK_INTERVAL", cast=int, default=10)
JOB_RECORD_NODE_USAGES_INTERVAL = config("JOB_RECORD_NODE_USAGES_INTERVAL", cast=int, default=30)
JOB_RECORD_USER_USAGES_INTERVAL = config("JOB_RECORD_USER_USAGES_INTERVAL", cast=int, default=10)
JOB_REVIEW_USERS_INTERVAL = config("JOB_REVIEW_USERS_INTERVAL", cast=int, default=10)
JOB_SEND_NOTIFICATIONS_INTERVAL = config("JOB_SEND_NOTIFICATIONS_INTERVAL", cast=int, default=30)
