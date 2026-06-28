#!/usr/bin/env python3
"""Generate frontend permission types from aquawash-backend/shared/permissions.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = BACKEND_ROOT / 'shared' / 'permissions.json'
DEFAULT_OUTPUT = BACKEND_ROOT.parent / 'aquawash-frontend' / 'lib' / 'permission-registry.generated.ts'


def main() -> None:
    parser = argparse.ArgumentParser(description='Sync permission registry to frontend TypeScript')
    parser.add_argument(
        '--output',
        type=Path,
        default=DEFAULT_OUTPUT,
        help='Path to permission-registry.generated.ts (default: sibling aquawash-frontend)',
    )
    args = parser.parse_args()

    registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
    permissions = registry['permissions']
    codes = [item['code'] for item in permissions]
    role_permissions = registry['rolePermissions']

    lines = [
        '/** AUTO-GENERATED — run: pnpm sync:permissions (from aquawash-frontend) */',
        '/* eslint-disable */',
        '',
        'export const PERMISSION_DEFINITIONS = [',
    ]

    for item in permissions:
        lines.append(
            "  { "
            f"code: '{item['code']}', "
            f"name: {json.dumps(item['name'])}, "
            f"module: {json.dumps(item['module'])} "
            "},"
        )

    lines.extend([
        '] as const',
        '',
        'export const PERMISSION_CODES = [',
    ])

    for code in codes:
        lines.append(f"  '{code}',")

    lines.extend([
        '] as const',
        '',
        'export type PermissionCode = (typeof PERMISSION_CODES)[number]',
        '',
        'export const ROLE_PERMISSIONS = {',
    ])

    for role_code, role_codes in role_permissions.items():
        if role_codes == '*':
            lines.append(f"  {role_code}: '*' as const,")
        else:
            joined = ', '.join(f"'{code}'" for code in role_codes)
            lines.append(f"  {role_code}: [{joined}] as const,")

    lines.extend([
        '} as const',
        '',
    ])

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote {args.output} ({len(codes)} permissions)')


if __name__ == '__main__':
    main()
