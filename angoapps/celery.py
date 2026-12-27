import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "angoapps.settings")

app = Celery("angoapps")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
