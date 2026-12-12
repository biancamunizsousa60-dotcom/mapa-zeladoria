#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

python manage.py shell -c "
from django.contrib.sites.models import Site
from django.contrib.auth import get_user_model

site, _ = Site.objects.get_or_create(id=1)
site.domain = 'mapa-zeladoria.onrender.com'
site.name = 'Mapa Colaborativo'
site.save()

User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'biancamunizsousa60@gmail.com', 'Admin@2026')
"