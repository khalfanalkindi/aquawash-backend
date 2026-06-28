# AquaWash Backend

Django REST API for AquaWash POS.

## Permission registry

Single source of truth for RBAC:

```
shared/permissions.json
```

- Backend reads it via `rbac/permission_registry.py` and seeds the DB (`python manage.py seed_demo`).
- Frontend syncs TypeScript types from the sibling repo:

```bash
# from aquawash-frontend/
pnpm sync:permissions
```

This runs `../aquawash-backend/scripts/sync-permissions.py` and writes `lib/permission-registry.generated.ts`.

Clone both repos side by side:

```
apps/
  aquawash-backend/
  aquawash-frontend/
```

## Local setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
