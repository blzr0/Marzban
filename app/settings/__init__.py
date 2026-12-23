"""Settings changed in the dashboard, read at the moment they are used.

The order is: the settings table -> .env -> the default in config.py (the
last two are whatever config.py already holds). The table is cached in
memory and reloaded after every successful commit, so a subscription fetch
never queries it. The panel runs as one uvicorn process, so the cache is
the only copy that has to stay in sync.
"""
import json
import os
import threading
from typing import Any, Dict, Optional

import config
from app.settings.registry import REGISTRY, SettingDef

_lock = threading.Lock()
_overrides: Optional[Dict[str, Any]] = None


def _rows_to_overrides(rows) -> Dict[str, Any]:
    return {row.key: json.loads(row.value) for row in rows if row.key in REGISTRY}


def reload(db) -> None:
    """Re-read the table; call after a commit that changed it."""
    from app.db import crud

    global _overrides
    with _lock:
        _overrides = _rows_to_overrides(crud.get_settings(db))


def overrides() -> Dict[str, Any]:
    global _overrides
    if _overrides is None:
        from app.db import GetDB, crud

        with _lock:
            if _overrides is None:
                with GetDB() as db:
                    _overrides = _rows_to_overrides(crud.get_settings(db))
    return _overrides


def env_value(key: str) -> Any:
    """The value a reset goes back to: from .env, else config.py's default."""
    return getattr(config, key)


def env_source(key: str) -> str:
    """"env" when .env (or the environment) sets the key, else "default"."""
    if key in os.environ:
        return "env"
    repository = getattr(getattr(config.config, "config", None), "repository", None)
    try:
        if repository is not None and key in repository:
            return "env"
    except Exception:
        pass
    return "default"


def get(key: str) -> Any:
    current = overrides()
    if key in current:
        return current[key]
    return env_value(key)


def get_definition(key: str) -> Optional[SettingDef]:
    return REGISTRY.get(key)


class _Settings:
    """`settings.SUB_PROFILE_TITLE` etc.: the current value of a registry key."""

    def __getattr__(self, key: str) -> Any:
        if key not in REGISTRY:
            raise AttributeError(key)
        return get(key)


settings = _Settings()
