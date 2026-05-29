import os
from celery import Celery
import billiard as multiprocessing
from celery.schedules import crontab


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings')
app = Celery('src')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
from celery.schedules import timedelta 




app.conf.beat_schedule = {
    "every-5-seconds": {
        "task": "apps.account.tasks.balance_calculation_tasks",
        "schedule": timedelta(seconds=3600),
    }
}

if __name__ == '__main__':
    multiprocessing.freeze_support()
