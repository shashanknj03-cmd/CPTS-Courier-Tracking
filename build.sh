#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Create the first admin login from environment variables (skipped if already exists)
python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
U=get_user_model(); n=os.environ.get('ADMIN_USER'); p=os.environ.get('ADMIN_PASSWORD')
if n and p and not U.objects.filter(username=n).exists(): U.objects.create_superuser(n,'',p)
"
