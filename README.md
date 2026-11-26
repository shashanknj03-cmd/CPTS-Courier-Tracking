# CPTS Courier Parcel Tracking System
Django app: booking counter, sorting hub, line haul transit, delivery, and a public tracking page.

Run locally:
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Deploy: push to GitHub, then on render.com choose New > Blueprint and select the repo.
Set ADMIN_PASSWORD when asked. Log in at /login/ with user `admin`.
