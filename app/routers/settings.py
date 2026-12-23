import json
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from app import logger
from app.db import Session, crud, get_db
from app.models.admin import Admin
from app.models.settings import (
    LinkInfo,
    LinkParse,
    SettingResponse,
    SettingsModify,
    SettingsResponse,
    SettingsWarning,
)
from app.settings import env_runtime, env_source, env_value, get, overrides, reload
from app.settings.registry import (
    REGISTRY,
    SETTINGS,
    SettingError,
    api_from_env,
    api_from_stored,
    auto_name_clash,
    describe_link,
    find_stub_rule,
    parse,
    runtime_from_stored,
    stub_rule_problems,
)
from app.utils import responses

router = APIRouter(tags=["Settings"], prefix="/api", responses={401: responses._401, 403: responses._403})


def _error(code: str, message: str, **params) -> dict:
    return SettingError(code, message, **params).detail()


def _runtime_values() -> Dict[str, Any]:
    return {s.key: get(s.key) for s in SETTINGS}


def _api_value(key: str, current: Dict[str, Any]) -> Any:
    definition = REGISTRY[key]
    if key in current:
        return api_from_stored(definition, current[key])
    return api_from_env(definition, env_value(key))


def build_settings_response() -> SettingsResponse:
    current = overrides()
    items = []
    for definition in SETTINGS:
        value = _api_value(definition.key, current)
        reset_value = api_from_env(definition, env_value(definition.key))
        meta = None
        if definition.kind == "links":
            links = {item["link"] for item in value + reset_value}
            meta = {"links": {link: LinkInfo(**describe_link(link)) for link in links}}
        items.append(SettingResponse(
            key=definition.key,
            group=definition.group,
            type=definition.kind,
            value=value,
            source="ui" if definition.key in current else env_source(definition.key),
            reset_value=reset_value,
            reset_source=env_source(definition.key),
            max_length=definition.max_length or None,
            choices=list(definition.choices) if definition.choices else None,
            meta=meta,
        ))
    warnings = [SettingsWarning(group=group, missing=missing)
                for group, missing in stub_rule_problems(_runtime_values()).items()]
    return SettingsResponse(settings=items, warnings=warnings)


def check_cross_rules(before: Dict[str, Any], after: Dict[str, Any], changed: set) -> Dict[str, dict]:
    """Rules over several keys, on runtime values. An enabled stub may not
    lose a required field; a stub already broken in .env only blocks a save
    that touches its switch or required fields, so the rest of that group
    (and other groups) can still be saved. The same goes for the AUTO
    all-servers name clashing with a profile."""
    errors = {}
    problems_before = stub_rule_problems(before)
    for group, missing in stub_rule_problems(after).items():
        rule = find_stub_rule(group)
        touched = changed & {rule.enabled, *rule.required}
        if group in problems_before and not touched:
            continue
        for key in missing:
            errors[key] = _error("stub_required", "Required while the stub is enabled")

    clash = auto_name_clash(after)
    if clash and changed & {"AUTO_SERVER_ALL_REMARK", "AUTO_SERVER_GROUPS"}:
        errors["AUTO_SERVER_ALL_REMARK"] = _error(
            "auto_name_taken", f'A profile is already called "{clash}"', name=clash)
    return errors


@router.get("/settings", response_model=SettingsResponse)
def get_settings(admin: Admin = Depends(Admin.check_sudo_admin)):
    """All dashboard-editable settings with their value and where it comes from."""
    return build_settings_response()


@router.put("/settings", response_model=SettingsResponse)
def modify_settings(
    modified: SettingsModify,
    db: Session = Depends(get_db),
    admin: Admin = Depends(Admin.check_sudo_admin),
):
    """Save several settings at once: either all of them are stored or none.
    Errors come as {key: {code, message, params}}."""
    current = overrides()
    errors = {}
    parsed = {}
    for key, value in modified.values.items():
        definition = REGISTRY.get(key)
        if definition is None:
            errors[key] = _error("unknown", "Unknown setting")
            continue
        try:
            parsed[key] = parse(definition, value, _api_value(key, current))
        except SettingError as exc:
            errors[key] = exc.detail()

    if not errors:
        before = _runtime_values()
        after = {**before, **{key: runtime_from_stored(REGISTRY[key], value) for key, value in parsed.items()}}
        errors = check_cross_rules(before, after, set(parsed))

    if errors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=errors)

    if parsed:
        crud.set_settings(db, {key: json.dumps(value, ensure_ascii=False) for key, value in parsed.items()})
        db.commit()
        reload(db)
        # values are left out: links may carry credentials
        logger.info(f'Settings changed by "{admin.username}": {", ".join(sorted(parsed))}')

    return build_settings_response()


@router.delete("/settings/{key}", response_model=SettingsResponse, responses={404: responses._404})
def reset_setting(
    key: str,
    db: Session = Depends(get_db),
    admin: Admin = Depends(Admin.check_sudo_admin),
):
    """Drop the dashboard value so the setting goes back to .env or its default."""
    if key not in REGISTRY:
        raise HTTPException(status_code=404, detail="Setting not found")

    if key in overrides():
        before = _runtime_values()
        after = {**before, key: env_runtime(key)}
        problems = check_cross_rules(before, after, {key})
        if problems:
            fields = ", ".join(sorted(problems))
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={key: _error("reset_blocked", f"Resetting would break: {fields}", fields=fields)},
            )

        crud.delete_setting(db, key)
        db.commit()
        reload(db)
        logger.info(f'Setting reset by "{admin.username}": {key}')

    return build_settings_response()


@router.post("/settings/parse-link", response_model=LinkInfo)
def parse_link(body: LinkParse, admin: Admin = Depends(Admin.check_sudo_admin)):
    """Check one extra link with the parser the subscription uses."""
    return LinkInfo(**describe_link(body.link.strip()))
