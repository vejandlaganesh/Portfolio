#!/usr/bin/env bash
# Render build: install deps, collect static files, migrate, and create the admin user.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput

# Creates the admin login from DJANGO_SUPERUSER_USERNAME / _EMAIL / _PASSWORD.
# Does nothing (and does not fail the build) if the user already exists.
python manage.py createsuperuser --noinput || echo "Superuser exists or env vars not set; skipping."
