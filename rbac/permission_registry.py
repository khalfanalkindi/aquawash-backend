import json
from functools import lru_cache
from pathlib import Path

REGISTRY_PATH = Path(__file__).resolve().parent.parent / 'shared' / 'permissions.json'


@lru_cache(maxsize=1)
def load_registry() -> dict:
    with REGISTRY_PATH.open(encoding='utf-8') as handle:
        return json.load(handle)


def get_permission_definitions() -> list[dict]:
    return load_registry()['permissions']


def get_all_permission_codes() -> list[str]:
    return [item['code'] for item in get_permission_definitions()]


def get_role_definitions() -> list[dict]:
    return load_registry()['roles']


def get_role_permission_map() -> dict[str, list[str]]:
    registry = load_registry()
    all_codes = get_all_permission_codes()
    resolved: dict[str, list[str]] = {}

    for role_code, codes in registry['rolePermissions'].items():
        if codes == '*':
            resolved[role_code] = list(all_codes)
        else:
            resolved[role_code] = list(codes)

    return resolved
