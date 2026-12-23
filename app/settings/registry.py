"""Every setting the dashboard can change: its type, group and checks.

A key missing here is refused by the API. A value comes in four shapes:
- env: what config.py holds for the key (from .env or its default),
- runtime: what the code reads (for most kinds the same as env),
- stored: JSON in the settings table; lists keep their structure there
  (order, switched-off links) even where .env has a flat string,
- api: what the dashboard edits (titles as a list, announce with real newlines).
"""
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
from urllib.parse import unquote, urlsplit


class SettingError(ValueError):
    """A refused value. `code` and `params` let the dashboard show the
    message in its own language; `message` is the English fallback."""

    def __init__(self, code: str, message: str, **params):
        super().__init__(message)
        self.code = code
        self.message = message
        self.params = params

    def detail(self) -> dict:
        return {"code": self.code, "message": self.message, "params": self.params}


@dataclass(frozen=True)
class SettingDef:
    key: str
    # text | multiline | url | interval | bool | choice | titles | stub_link
    # | links | tags | auto_groups | protocols | duration
    kind: str
    group: str
    max_length: int = 0
    required: bool = False
    choices: Tuple[str, ...] = ()


@dataclass(frozen=True)
class StubRule:
    """A stub subscription is only served when `enabled` and every `required`
    key are set; see get_resolved_sub and shows_expired_stub."""
    group: str
    enabled: str
    required: Tuple[str, ...]


XHTTP_MODES = ("", "auto", "packet-up", "stream-up", "stream-one")
SUPPORT_URL_SCHEMES = ("http", "https", "tg")
# outbound protocols AUTO_SERVER_EXCLUDE_PROTOCOLS can name (hysteria2 outbounds are "hysteria")
AUTO_PROTOCOLS = ("vless", "vmess", "trojan", "shadowsocks", "hysteria")

MAX_URL_LENGTH = 512
MAX_LINK_LENGTH = 4096
MAX_ANNOUNCE_LENGTH = 2048
MAX_TITLE_LENGTH = 128
MAX_TITLES = 20
MAX_INTERVAL = 8760
MAX_EXTRA_LINKS = 50
MAX_TAG_LENGTH = 128
MAX_TAGS = 100
MAX_AUTO_GROUPS = 20
MAX_AUTO_NAME_LENGTH = 64


def _stub_group(prefix: str, group: str) -> List[SettingDef]:
    return [
        SettingDef(f"{prefix}_SUB_ENABLED", "bool", group),
        SettingDef(f"{prefix}_SUB_LINK", "stub_link", group, max_length=MAX_LINK_LENGTH),
        SettingDef(f"{prefix}_SUB_TITLES", "titles", group, max_length=MAX_TITLE_LENGTH),
        SettingDef(f"{prefix}_SUB_SUPPORT_URL", "url", group, max_length=MAX_URL_LENGTH),
        SettingDef(f"{prefix}_SUB_UPDATE_INTERVAL", "interval", group),
        SettingDef(f"{prefix}_SUB_ANNOUNCE", "multiline", group, max_length=MAX_ANNOUNCE_LENGTH),
    ]


SETTINGS: List[SettingDef] = [
    SettingDef("DASHBOARD_TITLE", "text", "panel", max_length=64, required=True),

    SettingDef("SUB_PROFILE_TITLE", "text", "subscription", max_length=MAX_TITLE_LENGTH),
    SettingDef("SUB_PROFILE_TITLE_EMOJI", "text", "subscription", max_length=16),
    SettingDef("SUB_SUPPORT_URL", "url", "subscription", max_length=MAX_URL_LENGTH),
    SettingDef("SUB_UPDATE_INTERVAL", "interval", "subscription"),
    SettingDef("SUB_ANNOUNCE", "multiline", "subscription", max_length=MAX_ANNOUNCE_LENGTH),

    *_stub_group("EXPIRED", "expired_sub"),
    *_stub_group("DELETED", "deleted_sub"),
    *_stub_group("REVOKED", "revoked_sub"),

    SettingDef("USE_CUSTOM_JSON_DEFAULT", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_V2RAYN", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_V2RAYNG", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_STREISAND", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_HAPP", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_INCY", "bool", "client_formats"),
    SettingDef("USE_CUSTOM_JSON_FOR_DODO", "bool", "client_formats"),
    SettingDef("XHTTP_MODE_IOS", "choice", "client_formats", choices=XHTTP_MODES),

    SettingDef("EXTRA_SUB_ENABLED", "bool", "extra_sub"),
    SettingDef("EXTRA_SUB_LINKS", "links", "extra_sub", max_length=MAX_LINK_LENGTH),
    SettingDef("EXTRA_SUB_REQUIRED_INBOUND", "tags", "extra_sub", max_length=MAX_TAG_LENGTH),

    SettingDef("AUTO_SERVER_ENABLED", "bool", "auto_server"),
    SettingDef("AUTO_SERVER_GROUPS", "auto_groups", "auto_server", max_length=MAX_AUTO_NAME_LENGTH),
    SettingDef("AUTO_SERVER_ALL_REMARK", "text", "auto_server", max_length=MAX_AUTO_NAME_LENGTH),
    SettingDef("AUTO_SERVER_EXCLUDE_PROTOCOLS", "protocols", "auto_server", choices=AUTO_PROTOCOLS),
    SettingDef("AUTO_SERVER_PROBE_INTERVAL", "duration", "auto_server", required=True),
]

REGISTRY: Dict[str, SettingDef] = {s.key: s for s in SETTINGS}

# EXPIRED needs only a link: without titles it still serves (see shows_expired_stub)
STUB_RULES: List[StubRule] = [
    StubRule("expired_sub", "EXPIRED_SUB_ENABLED", ("EXPIRED_SUB_LINK",)),
    StubRule("deleted_sub", "DELETED_SUB_ENABLED", ("DELETED_SUB_LINK", "DELETED_SUB_TITLES")),
    StubRule("revoked_sub", "REVOKED_SUB_ENABLED", ("REVOKED_SUB_LINK", "REVOKED_SUB_TITLES")),
]

_STUB_LINK_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://[^\s#]+$")
_DURATION_RE = re.compile(r"^[1-9]\d*[smh]$")
_PROTOCOL_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def _has_control_chars(value: str, allow_newlines: bool = False) -> bool:
    for ch in value:
        if allow_newlines and ch == "\n":
            continue
        if unicodedata.category(ch) in ("Cc", "Zl", "Zp"):
            return True
    return False


def _check_length(value: str, limit: int) -> None:
    if limit and len(value) > limit:
        raise SettingError("too_long", f"At most {limit} characters", max=limit)


def _need_string(value: Any) -> str:
    if not isinstance(value, str):
        raise SettingError("not_string", "Must be a string")
    return value


def _need_list(value: Any, limit: int) -> list:
    if not isinstance(value, list):
        raise SettingError("not_list", "Must be a list")
    if len(value) > limit:
        raise SettingError("too_many", f"At most {limit} items", max=limit)
    return value


def _single_line(value: str) -> str:
    if _has_control_chars(value):
        raise SettingError("line_breaks", "Line breaks and control characters are not allowed")
    return value


def _parse_text(definition: SettingDef, value: Any) -> str:
    value = _single_line(_need_string(value))
    _check_length(value, definition.max_length)
    if definition.required and not value.strip():
        raise SettingError("required", "Must not be empty")
    return value


def _parse_multiline(definition: SettingDef, value: Any) -> str:
    value = _need_string(value).replace("\r\n", "\n").replace("\r", "\n")
    if _has_control_chars(value, allow_newlines=True):
        raise SettingError("control_chars", "Control characters are not allowed")
    _check_length(value, definition.max_length)
    return value


def _parse_url(definition: SettingDef, value: Any) -> str:
    """Sent as the support-url header, so plain printable ASCII only."""
    value = _need_string(value)
    if value == "":
        return value
    _check_length(value, definition.max_length)
    if not all(0x21 <= ord(ch) <= 0x7e for ch in value):
        raise SettingError("url_ascii", "Only ASCII characters without spaces or line breaks are allowed")
    try:
        parts = urlsplit(value)
    except ValueError:
        raise SettingError("url_invalid", "Not a valid URL")
    scheme = parts.scheme.lower()
    if scheme not in SUPPORT_URL_SCHEMES:
        raise SettingError("url_scheme", "Must start with http://, https:// or tg://")
    if scheme in ("http", "https") and not parts.netloc:
        raise SettingError("url_invalid", "Not a valid URL")
    if scheme == "tg" and not (parts.netloc or parts.path or parts.query):
        raise SettingError("url_invalid", "Not a valid URL")
    return value


def _parse_interval(definition: SettingDef, value: Any) -> str:
    if isinstance(value, bool):
        raise SettingError("not_integer", "Must be a whole number")
    if isinstance(value, str) and re.fullmatch(r"\s*\d+\s*", value):
        value = int(value)
    if not isinstance(value, int):
        raise SettingError("not_integer", "Must be a whole number")
    if value < 1:
        raise SettingError("min", "Must be at least 1", min=1)
    if value > MAX_INTERVAL:
        raise SettingError("max", f"Must be at most {MAX_INTERVAL}", max=MAX_INTERVAL)
    return str(value)


def _parse_bool(definition: SettingDef, value: Any) -> bool:
    if not isinstance(value, bool):
        raise SettingError("not_bool", "Must be true or false")
    return value


def _parse_choice(definition: SettingDef, value: Any) -> str:
    if value not in definition.choices:
        choices = ", ".join(c or '""' for c in definition.choices)
        raise SettingError("choice", "Must be one of: " + choices, choices=choices)
    return value


def _parse_titles(definition: SettingDef, value: Any) -> str:
    """One title per item; stored joined with "|" like the .env format."""
    value = _need_list(value, MAX_TITLES)
    if not all(isinstance(v, str) for v in value):
        raise SettingError("not_list", "Must be a list of strings")
    titles = [v.strip() for v in value if v.strip()]
    for title in titles:
        if "|" in title:
            raise SettingError("pipe", 'Titles must not contain "|"')
        _single_line(title)
        if len(title) > definition.max_length:
            raise SettingError("title_too_long", f"Each title is at most {definition.max_length} characters",
                               max=definition.max_length)
    return "|".join(titles)


def _parse_stub_link(definition: SettingDef, value: Any) -> str:
    """A share link make_stub_links can append "#title" to: scheme://..., no
    spaces and no fragment of its own."""
    value = _need_string(value).strip()
    if value == "":
        return value
    _check_length(value, definition.max_length)
    if not _STUB_LINK_RE.match(value):
        raise SettingError("stub_link", "Must be a share link like vless://..., without spaces or #")
    return value


def _parse_links(definition: SettingDef, value: Any, known: Set[str]) -> list:
    """[{"link", "enabled"}]. A new or edited link must pass parse_share_link,
    the parser the subscription uses; one already in the current value (e.g.
    from .env) is kept as is even if it doesn't parse."""
    # imported here: app.subscription imports app.settings
    from app.subscription.link_parser import parse_share_link

    items = _need_list(value, MAX_EXTRA_LINKS)
    links = []
    for index, item in enumerate(items, start=1):
        if not isinstance(item, dict) or not isinstance(item.get("link"), str) \
                or not isinstance(item.get("enabled", True), bool):
            raise SettingError("not_list", "Must be a list of links")
        link = item["link"].strip()
        if not link:
            raise SettingError("link_empty", f"Link {index} is empty", index=index)
        if len(link) > definition.max_length:
            raise SettingError("link_too_long", f"Link {index} is longer than {definition.max_length} characters",
                               index=index, max=definition.max_length)
        # the #name may have spaces (see README); the rest of the link may not
        if _has_control_chars(link) or "|" in link or any(ch.isspace() for ch in link.split("#", 1)[0]):
            raise SettingError("link_spaces", f'Link {index}: no spaces before #, line breaks or "|"',
                               index=index)
        if link not in known and parse_share_link(link) is None:
            raise SettingError("link_invalid", f"Link {index} is not a valid vless:// or hysteria2:// link",
                               index=index)
        links.append({"link": link, "enabled": item.get("enabled", True)})
    return links


def _clean_tag(tag: Any, separators: str) -> str:
    if not isinstance(tag, str):
        raise SettingError("not_list", "Must be a list of inbound tags")
    tag = _single_line(tag.strip())
    if not tag:
        raise SettingError("tag_empty", "Inbound tags must not be empty")
    if any(sep in tag for sep in separators):
        raise SettingError("tag_separator", f"Inbound tags must not contain {' '.join(separators)}",
                           chars=" ".join(separators))
    _check_length(tag, MAX_TAG_LENGTH)
    return tag


def _unique(values: list) -> list:
    return list(dict.fromkeys(values))


def _parse_tags(definition: SettingDef, value: Any) -> list:
    """Inbound tags; .env joins them with ","."""
    return _unique([_clean_tag(tag, ",") for tag in _need_list(value, MAX_TAGS)])


def _parse_auto_groups(definition: SettingDef, value: Any) -> list:
    """[{"name", "tags"}]; .env writes them as "Name=TAG1,TAG2;Name2=TAG3". The
    v2ray-json builder keys groups by name, so names must be unique."""
    groups, names = [], set()
    for index, group in enumerate(_need_list(value, MAX_AUTO_GROUPS), start=1):
        if not isinstance(group, dict) or not isinstance(group.get("name"), str) \
                or not isinstance(group.get("tags"), list):
            raise SettingError("not_list", "Must be a list of profiles")
        name = _single_line(group["name"].strip())
        if not name:
            raise SettingError("group_name_empty", f"Profile {index} has no name", index=index)
        if any(sep in name for sep in "=;"):
            raise SettingError("group_name_chars", f'Profile {index}: the name must not contain "=" or ";"',
                               index=index)
        if len(name) > definition.max_length:
            raise SettingError("group_name_long", f"Profile {index}: the name is longer than "
                               f"{definition.max_length} characters", index=index, max=definition.max_length)
        if name in names:
            raise SettingError("group_name_taken", f'Profile name "{name}" is used twice', name=name)
        names.add(name)
        tags = _unique([_clean_tag(tag, ",;=") for tag in group["tags"]])
        if not tags:
            raise SettingError("group_no_tags", f"Profile {index} has no inbounds", index=index)
        groups.append({"name": name, "tags": tags})
    return groups


def _parse_protocols(definition: SettingDef, value: Any) -> list:
    protocols = []
    for protocol in _need_list(value, MAX_TAGS):
        if not isinstance(protocol, str) or not _PROTOCOL_RE.match(protocol.strip().lower()):
            raise SettingError("protocol_invalid", "Must be a list of protocol names")
        protocols.append(protocol.strip().lower())
    return _unique(protocols)


def _parse_duration(definition: SettingDef, value: Any) -> str:
    value = _need_string(value).strip()
    if not _DURATION_RE.match(value):
        raise SettingError("duration", "A number with s, m or h, e.g. 30s, 2m or 1h")
    return value


_PARSERS: Dict[str, Callable] = {
    "text": _parse_text,
    "multiline": _parse_multiline,
    "url": _parse_url,
    "interval": _parse_interval,
    "bool": _parse_bool,
    "choice": _parse_choice,
    "titles": _parse_titles,
    "stub_link": _parse_stub_link,
    "tags": _parse_tags,
    "auto_groups": _parse_auto_groups,
    "protocols": _parse_protocols,
    "duration": _parse_duration,
}


def parse(definition: SettingDef, value: Any, current_api: Any = None) -> Any:
    """API value -> stored value; raises SettingError. `current_api` is the
    value the dashboard showed, so unchanged links aren't parsed again."""
    if definition.kind == "links":
        known = {item["link"] for item in (current_api or [])}
        return _parse_links(definition, value, known)
    value = _PARSERS[definition.kind](definition, value)
    if definition.key == "AUTO_SERVER_ALL_REMARK":
        value = value.strip()
    return value


def _split(raw: str, sep: str) -> List[str]:
    return [part.strip() for part in str(raw).split(sep) if part.strip()]


def runtime_from_stored(definition: SettingDef, stored: Any) -> Any:
    if definition.kind == "links":
        return [item["link"] for item in stored if item.get("enabled", True)]
    if definition.kind == "auto_groups":
        return [(group["name"], list(group["tags"])) for group in stored]
    return stored


def runtime_from_env(definition: SettingDef, env: Any) -> Any:
    """config.py already parses AUTO_SERVER_GROUPS and the protocols; the
    links and the required inbounds are flat strings there."""
    if definition.kind == "links":
        return _split(env, "|")
    if definition.kind == "tags":
        return _split(env, ",")
    return env


def api_from_stored(definition: SettingDef, stored: Any) -> Any:
    return _to_api(definition, stored)


def api_from_env(definition: SettingDef, env: Any) -> Any:
    if definition.kind == "links":
        return [{"link": link, "enabled": True} for link in _split(env, "|")]
    if definition.kind == "tags":
        return _split(env, ",")
    if definition.kind == "auto_groups":
        return [{"name": name, "tags": list(tags)} for name, tags in env]
    return _to_api(definition, env)


def _to_api(definition: SettingDef, value: Any) -> Any:
    if definition.kind == "titles":
        return _split(value, "|")
    if definition.kind == "multiline":
        return str(value).replace("\\n", "\n")
    if definition.kind == "interval":
        return str(value)
    if definition.kind in ("links", "tags", "auto_groups", "protocols"):
        return [dict(item) if isinstance(item, dict) else item for item in value]
    return value


def describe_link(link: str) -> dict:
    """What the dashboard shows in a link row: the same parser the
    subscription uses decides `valid`; a link it refuses still gets its
    scheme, port and #name read off the URL for display."""
    from app.subscription.link_parser import parse_share_link

    parsed = parse_share_link(link)
    if parsed is not None:
        return {"valid": True, "protocol": parsed["protocol"], "port": parsed["port"],
                "remark": parsed["remark"], "address": parsed["address"]}
    info = {"valid": False, "protocol": link.split("://", 1)[0].lower() if "://" in link else "",
            "port": None, "remark": "", "address": ""}
    try:
        parts = urlsplit(link)
        info["remark"] = unquote(parts.fragment)
        info["address"] = parts.hostname or ""
        info["port"] = parts.port
    except ValueError:
        pass
    return info


def stub_rule_problems(values: Dict[str, Any]) -> Dict[str, List[str]]:
    """{group: [missing keys]} of the stubs that are enabled but would not be
    served. `values` are runtime values."""
    problems = {}
    for rule in STUB_RULES:
        if values[rule.enabled]:
            missing = [key for key in rule.required if not values[key]]
            if missing:
                problems[rule.group] = missing
    return problems


def find_stub_rule(group: str) -> Optional[StubRule]:
    return next((rule for rule in STUB_RULES if rule.group == group), None)


def auto_name_clash(values: Dict[str, Any]) -> Optional[str]:
    """The all-servers profile can't share a name with an explicit one: both
    would land in the subscription under the same remarks."""
    remark = values["AUTO_SERVER_ALL_REMARK"]
    if remark and any(name == remark for name, _ in values["AUTO_SERVER_GROUPS"]):
        return remark
    return None
