from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel


class SettingResponse(BaseModel):
    key: str
    group: str
    type: str
    value: Any
    source: Literal["ui", "env", "default"]
    # what a reset brings back: the .env value, else the default
    reset_value: Any
    reset_source: Literal["env", "default"]
    max_length: Optional[int] = None
    choices: Optional[List[str]] = None


class SettingsWarning(BaseModel):
    group: str
    missing: List[str]


class SettingsResponse(BaseModel):
    settings: List[SettingResponse]
    # enabled stubs that miss a required field and are not served
    warnings: List[SettingsWarning]


class SettingsModify(BaseModel):
    values: Dict[str, Any]
