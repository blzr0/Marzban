"""Every setting the dashboard can change: its type, group and checks.

A key missing here is refused by the API. Values have three shapes:
- runtime: what the code reads (same as the matching name in config.py),
- stored: the runtime value as JSON in the settings table,
- api: what the dashboard edits (titles as a list, announce with real newlines).
"""
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlsplit


class SettingError(ValueError):
    pass


@dataclass(frozen=True)
class SettingDef:
    key: str
    kind: str  # text | multiline | url | interval | bool | choice | titles | stub_link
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

MAX_URL_LENGTH = 512
MAX_STUB_LINK_LENGTH = 4096
MAX_ANNOUNCE_LENGTH = 2048
MAX_TITLE_LENGTH = 128
MAX_TITLES = 20
MAX_INTERVAL = 8760


def _stub_group(prefix: str, group: str) -> List[SettingDef]:
    return [
        SettingDef(f"{prefix}_SUB_ENABLED", "bool", group),
        SettingDef(f"{prefix}_SUB_LINK", "stub_link", group, max_length=MAX_STUB_LINK_LENGTH),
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
]

REGISTRY: Dict[str, SettingDef] = {s.key: s for s in SETTINGS}

# EXPIRED needs only a link: without titles it still serves (see shows_expired_stub)
STUB_RULES: List[StubRule] = [
    StubRule("expired_sub", "EXPIRED_SUB_ENABLED", ("EXPIRED_SUB_LINK",)),
    StubRule("deleted_sub", "DELETED_SUB_ENABLED", ("DELETED_SUB_LINK", "DELETED_SUB_TITLES")),
    StubRule("revoked_sub", "REVOKED_SUB_ENABLED", ("REVOKED_SUB_LINK", "REVOKED_SUB_TITLES")),
]

_STUB_LINK_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://[^\s#]+$")


def _has_control_chars(value: str, allow_newlines: bool = False) -> bool:
    for ch in value:
        if allow_newlines and ch == "\n":
            continue
        if unicodedata.category(ch) in ("Cc", "Zl", "Zp"):
            return True
    return False


def _check_length(definition: SettingDef, value: str) -> None:
    if definition.max_length and len(value) > definition.max_length:
        raise SettingError(f"At most {definition.max_length} characters")


def _parse_text(definition: SettingDef, value: Any) -> str:
    if not isinstance(value, str):
        raise SettingError("Must be a string")
    if _has_control_chars(value):
        raise SettingError("Line breaks and control characters are not allowed")
    _check_length(definition, value)
    if definition.required and not value.strip():
        raise SettingError("Must not be empty")
    return value


def _parse_multiline(definition: SettingDef, value: Any) -> str:
    if not isinstance(value, str):
        raise SettingError("Must be a string")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    if _has_control_chars(value, allow_newlines=True):
        raise SettingError("Control characters are not allowed")
    _check_length(definition, value)
    return value


def _parse_url(definition: SettingDef, value: Any) -> str:
    """Sent as the support-url header, so plain printable ASCII only."""
    if not isinstance(value, str):
        raise SettingError("Must be a string")
    if value == "":
        return value
    _check_length(definition, value)
    if not all(0x21 <= ord(ch) <= 0x7e for ch in value):
        raise SettingError("Only ASCII characters without spaces or line breaks are allowed")
    try:
        parts = urlsplit(value)
    except ValueError:
        raise SettingError("Not a valid URL")
    if parts.scheme.lower() not in SUPPORT_URL_SCHEMES:
        raise SettingError("Must start with http://, https:// or tg://")
    if parts.scheme.lower() in ("http", "https") and not parts.netloc:
        raise SettingError("Not a valid URL")
    if parts.scheme.lower() == "tg" and not (parts.netloc or parts.path or parts.query):
        raise SettingError("Not a valid URL")
    return value


def _parse_interval(definition: SettingDef, value: Any) -> str:
    if isinstance(value, bool):
        raise SettingError("Must be a whole number")
    if isinstance(value, str) and re.fullmatch(r"\s*\d+\s*", value):
        value = int(value)
    if not isinstance(value, int):
        raise SettingError("Must be a whole number")
    if value < 1:
        raise SettingError("Must be at least 1")
    if value > MAX_INTERVAL:
        raise SettingError(f"Must be at most {MAX_INTERVAL}")
    return str(value)


def _parse_bool(definition: SettingDef, value: Any) -> bool:
    if not isinstance(value, bool):
        raise SettingError("Must be true or false")
    return value


def _parse_choice(definition: SettingDef, value: Any) -> str:
    if value not in definition.choices:
        raise SettingError("Must be one of: " + ", ".join(c or '""' for c in definition.choices))
    return value


def _parse_titles(definition: SettingDef, value: Any) -> str:
    """One title per item; stored joined with "|" like the .env format."""
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise SettingError("Must be a list of strings")
    titles = [v.strip() for v in value if v.strip()]
    if len(titles) > MAX_TITLES:
        raise SettingError(f"At most {MAX_TITLES} titles")
    for title in titles:
        if "|" in title:
            raise SettingError('Titles must not contain "|"')
        if _has_control_chars(title):
            raise SettingError("Line breaks and control characters are not allowed")
        if len(title) > definition.max_length:
            raise SettingError(f"Each title is at most {definition.max_length} characters")
    return "|".join(titles)


def _parse_stub_link(definition: SettingDef, value: Any) -> str:
    """A share link make_stub_links can append "#title" to: scheme://..., no
    spaces and no fragment of its own."""
    if not isinstance(value, str):
        raise SettingError("Must be a string")
    value = value.strip()
    if value == "":
        return value
    _check_length(definition, value)
    if not _STUB_LINK_RE.match(value):
        raise SettingError("Must be a share link like vless://..., without spaces or #")
    return value


_PARSERS = {
    "text": _parse_text,
    "multiline": _parse_multiline,
    "url": _parse_url,
    "interval": _parse_interval,
    "bool": _parse_bool,
    "choice": _parse_choice,
    "titles": _parse_titles,
    "stub_link": _parse_stub_link,
}


def parse(definition: SettingDef, value: Any) -> Any:
    """API value -> runtime value; raises SettingError."""
    return _PARSERS[definition.kind](definition, value)


def to_api(definition: SettingDef, value: Any) -> Any:
    """Runtime value (from the table, .env or config.py) -> API value."""
    if definition.kind == "titles":
        return [t.strip() for t in str(value).split("|") if t.strip()]
    if definition.kind == "multiline":
        return str(value).replace("\\n", "\n")
    if definition.kind == "interval":
        return str(value)
    return value


def stub_rule_problems(values: Dict[str, Any]) -> Dict[str, List[str]]:
    """{group: [missing keys]} of the stubs that are enabled but would not be served."""
    problems = {}
    for rule in STUB_RULES:
        if values[rule.enabled]:
            missing = [key for key in rule.required if not values[key]]
            if missing:
                problems[rule.group] = missing
    return problems


def find_stub_rule(group: str) -> Optional[StubRule]:
    return next((rule for rule in STUB_RULES if rule.group == group), None)
