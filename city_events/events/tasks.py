from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now, timedelta
from .models import Event

@shared_task
def send_email_task(subject, message, recipient):
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )

@shared_task
def send_event_reminders():
    """Рассылка напоминаний за 1 день и за 6 часов до события"""
    events = Event.objects.all()
    for event in events:
        # напоминание за 1 день
        if event.meeting_time.date() == (now().date() + timedelta(days=1)):
            for user in event.users.all():
                send_email_task.delay(
                    subject=f"Напоминание: {event.name}",
                    message=f"Уже завтра! {event.description}\nВремя: {event.meeting_time}",
                    recipient=user.email
                )
        # напоминание за 6 часов
        if event.meeting_time - timedelta(hours=6) <= now() <= event.meeting_time:
            for user in event.users.all():
                send_email_task.delay(
                    subject=f"Скоро начинается {event.name}",
                    message=f"Через 6 часов! {event.description}\nВремя: {event.meeting_time}",
                    recipient=user.email
                )
