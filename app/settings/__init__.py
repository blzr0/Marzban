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
from functools import lru_cache
from typing import Any, Dict, Optional, Tuple

import config
from app.settings.registry import REGISTRY, SettingDef, runtime_from_env, runtime_from_stored

_lock = threading.Lock()
# key -> (stored value, runtime value)
_cache: Optional[Dict[str, Tuple[Any, Any]]] = None


def _rows_to_cache(rows) -> Dict[str, Tuple[Any, Any]]:
    cache = {}
    for row in rows:
        definition = REGISTRY.get(row.key)
        if definition is not None:
            stored = json.loads(row.value)
            cache[row.key] = (stored, runtime_from_stored(definition, stored))
    return cache


def reload(db) -> None:
    """Re-read the table; call after a commit that changed it."""
    from app.db import crud

    global _cache
    with _lock:
        _cache = _rows_to_cache(crud.get_settings(db))


def _current() -> Dict[str, Tuple[Any, Any]]:
    global _cache
    if _cache is None:
        from app.db import GetDB, crud

        with _lock:
            if _cache is None:
                with GetDB() as db:
                    _cache = _rows_to_cache(crud.get_settings(db))
    return _cache


def overrides() -> Dict[str, Any]:
    """{key: stored value} of everything changed in the dashboard."""
    return {key: stored for key, (stored, _) in _current().items()}


def env_value(key: str) -> Any:
    """What config.py holds: from .env, else its default. A reset goes back to it."""
    return getattr(config, key)


@lru_cache(maxsize=None)
def env_runtime(key: str) -> Any:
    return runtime_from_env(REGISTRY[key], env_value(key))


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
    """The runtime value of a registry key."""
    entry = _current().get(key)
    if entry is not None:
        return entry[1]
    return env_runtime(key)


def get_definition(key: str) -> Optional[SettingDef]:
    return REGISTRY.get(key)


class _Settings:
    """`settings.SUB_PROFILE_TITLE` etc.: the current value of a registry key."""

    def __getattr__(self, key: str) -> Any:
        if key not in REGISTRY:
            raise AttributeError(key)
        return get(key)


settings = _Settings()
