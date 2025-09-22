from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    notify = models.BooleanField(default=True)

    def __str__(self):
        return self.username

class Event(models.Model):
    name = models.CharField(max_length=255)
    meeting_time = models.DateTimeField()
    description = models.TextField(blank=True)
    place = models.CharField(max_length=255, blank=True)  # добавил place для письма
    participants = models.ManyToManyField('events.CustomUser', related_name='events', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['meeting_time']

    def __str__(self):
        return f"{self.name} @ {self.meeting_time.isoformat()}"
