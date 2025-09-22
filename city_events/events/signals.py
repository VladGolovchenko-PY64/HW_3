from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Event
from .tasks import send_email_task

User = get_user_model()

@receiver(post_save, sender=Event)
def notify_new_event(sender, instance, created, **kwargs):
    """Оповещение всех пользователей при создании нового события"""
    if created:
        users = User.objects.filter(notify=True)
        for user in users:
            send_email_task.delay(
                subject=f"Новое мероприятие: {instance.name}",
                message=f"{instance.description}\n\nВремя: {instance.meeting_time}",
                recipient=user.email
            )
