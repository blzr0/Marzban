import json
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status

from app import logger
from app.db import Session, crud, get_db
from app.models.admin import Admin
from app.models.settings import SettingResponse, SettingsModify, SettingsResponse, SettingsWarning
from app.settings import env_source, env_value, overrides, reload
from app.settings.registry import (
    REGISTRY,
    SETTINGS,
    SettingError,
    find_stub_rule,
    parse,
    stub_rule_problems,
    to_api,
)
from app.utils import responses

router = APIRouter(tags=["Settings"], prefix="/api", responses={401: responses._401, 403: responses._403})


def _effective(current: Dict[str, Any]) -> Dict[str, Any]:
    return {s.key: current[s.key] if s.key in current else env_value(s.key) for s in SETTINGS}


def build_settings_response() -> SettingsResponse:
    current = overrides()
    items = []
    for definition in SETTINGS:
        reset_value = env_value(definition.key)
        items.append(SettingResponse(
            key=definition.key,
            group=definition.group,
            type=definition.kind,
            value=to_api(definition, current.get(definition.key, reset_value)),
            source="ui" if definition.key in current else env_source(definition.key),
            reset_value=to_api(definition, reset_value),
            reset_source=env_source(definition.key),
            max_length=definition.max_length or None,
            choices=list(definition.choices) if definition.choices else None,
        ))
    warnings = [SettingsWarning(group=group, missing=missing)
                for group, missing in stub_rule_problems(_effective(current)).items()]
    return SettingsResponse(settings=items, warnings=warnings)


def check_stub_rules(before: Dict[str, Any], after: Dict[str, Any], changed: set) -> Dict[str, str]:
    """An enabled stub may not lose a required field. A stub already broken
    in .env only blocks a save that touches its switch or required fields,
    so the rest of that group (and other groups) can still be saved."""
    errors = {}
    problems_before = stub_rule_problems(before)
    for group, missing in stub_rule_problems(after).items():
        rule = find_stub_rule(group)
        touched = changed & {rule.enabled, *rule.required}
        if group in problems_before and not touched:
            continue
        for key in missing:
            errors[key] = "Required while the stub is enabled"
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
    """Save several settings at once: either all of them are stored or none."""
    errors = {}
    parsed = {}
    for key, value in modified.values.items():
        definition = REGISTRY.get(key)
        if definition is None:
            errors[key] = "Unknown setting"
            continue
        try:
            parsed[key] = parse(definition, value)
        except SettingError as exc:
            errors[key] = str(exc)

    if not errors:
        before = _effective(overrides())
        errors = check_stub_rules(before, {**before, **parsed}, set(parsed))

    if errors:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=errors)

    if parsed:
        crud.set_settings(db, {key: json.dumps(value, ensure_ascii=False) for key, value in parsed.items()})
        db.commit()
        reload(db)
        # values are left out: stub links may carry credentials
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

    current = overrides()
    if key in current:
        before = _effective(current)
        after = {**before, key: env_value(key)}
        missing = check_stub_rules(before, after, {key})
        if missing:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={key: "The stub would stay enabled without " + ", ".join(sorted(missing))},
            )

        crud.delete_setting(db, key)
        db.commit()
        reload(db)
        logger.info(f'Setting reset by "{admin.username}": {key}')

    return build_settings_response()
