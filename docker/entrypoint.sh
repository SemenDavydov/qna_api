#!/usr/bin/env bash
set -e

# PYTHONPATH уже указывали в Dockerfile, но на всякий случай:
export PYTHONPATH=${PYTHONPATH:-/app}

# autodetect settings, если не прокинули
if [ -z "${DJANGO_SETTINGS_MODULE}" ]; then
  if [ -f "/app/qna_api/settings.py" ]; then
    export DJANGO_SETTINGS_MODULE="qna_api.settings"
  elif [ -f "/app/config/settings.py" ]; then
    export DJANGO_SETTINGS_MODULE="config.settings"
  else
    echo "Не найден settings.py (ожидал /app/qna_api/settings.py или /app/config/settings.py)."
    exit 1
  fi
fi

# ждём Postgres
DB_URL="${DATABASE_URL:-postgresql://qna_user:qna_password@db:5432/qna_db}"
echo "Waiting for Postgres at ${DB_URL} ..."
python - <<PY
import sys, time
import urllib.parse as u
import psycopg
url = u.urlparse("${DB_URL}")
for i in range(60):
    try:
        with psycopg.connect(
            host=url.hostname, port=url.port or 5432,
            user=url.username, password=url.password, dbname=url.path.lstrip("/")
        ):
            break
    except Exception:
        time.sleep(1)
else:
    sys.exit(1)
print("Postgres is up!")
PY

python manage.py migrate --noinput

# collectstatic, если доступен
if python - <<'PY'
import importlib, sys
try:
    importlib.import_module("django.core.management.commands.collectstatic")
except Exception:
    sys.exit(1)
PY
then
  python manage.py collectstatic --noinput || true
fi

WSGI_MODULE="$(printf '%s' "${DJANGO_SETTINGS_MODULE%%.*}.wsgi:application")"

# Запуск приложения
exec gunicorn "${WSGI_MODULE}" --bind 0.0.0.0:8000 --workers 3 || \
exec python manage.py runserver 0.0.0.0:8000
