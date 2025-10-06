from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now, timedelta
from .models import Event

@shared_task
def send_email_task(subject, message, recipient):
    """Отправка письма"""
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )

@shared_task
def send_event_reminder_1_day():
    """Напоминание за 1 день до события"""
    today = now().date()
    events = Event.objects.filter(meeting_time__date=today + timedelta(days=1))
    for event in events:
        for user in event.users.all():
            send_email_task.delay(
                subject=f"Напоминание: {event.name}",
                message=f"Уже завтра! {event.description}\nВремя: {event.meeting_time}",
                recipient=user.email
            )

@shared_task
def send_event_reminder_6_hours():
    """Напоминание за 6 часов до события"""
    events = Event.objects.all()
    for event in events:
        if event.meeting_time - timedelta(hours=6) <= now() <= event.meeting_time:
            for user in event.users.all():
                send_email_task.delay(
                    subject=f"Скоро начинается {event.name}",
                    message=f"Через 6 часов! {event.description}\nВремя: {event.meeting_time}",
                    recipient=user.email
                )
