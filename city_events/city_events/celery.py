import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'city_events.settings')

app = Celery('city_events')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
