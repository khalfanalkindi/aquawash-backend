#!/bin/sh
set -e

echo "Running database migrations..."
python manage.py migrate --noinput

if [ "$SEED_DEMO" = "true" ]; then
  echo "Seeding demo data (permissions, roles, branches, users)..."
  python manage.py seed_demo
fi

PORT="${PORT:-8000}"
WORKERS="${GUNICORN_WORKERS:-2}"

echo "Starting Gunicorn on port ${PORT}..."
exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT}" \
  --workers "${WORKERS}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
