import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'city_events.settings')

app = Celery('city_events')

# Загружаем конфиг из settings (CELERY_*)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Авто-обнаружить таски в приложениях
app.autodiscover_tasks()
