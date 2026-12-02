#!/bin/sh
set -eu

echo "==> Application des migrations"
python manage.py migrate --noinput

echo "==> Vérification / création du superuser"
if [ -n "${DJANGO_SUPERUSER_EMAIL:-}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
    python manage.py shell -c "
from users.models import CustomUser
if not CustomUser.objects.filter(is_superuser=True).exists():
    CustomUser.objects.create_superuser(
        email='${DJANGO_SUPERUSER_EMAIL}',
        password='${DJANGO_SUPERUSER_PASSWORD}',
    )
    print('Superuser créé : ${DJANGO_SUPERUSER_EMAIL}')
else:
    print('Superuser déjà présent, rien à faire')
"
fi

echo "==> Démarrage de Gunicorn"
exec gunicorn weeb_api.wsgi:application --bind "0.0.0.0:${PORT:-8000}"