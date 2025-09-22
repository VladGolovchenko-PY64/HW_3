from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Event

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'is_staff', 'notify')
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('notify',)}),
    )

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'meeting_time', 'place')
    search_fields = ('name', 'description', 'place')
    list_filter = ('meeting_time',)
