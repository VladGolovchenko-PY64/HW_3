from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Event

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('username', 'email', 'password')

    def create(self, validated_data):
        user = User(username=validated_data['username'], email=validated_data.get('email', ''))
        user.set_password(validated_data['password'])
        user.save()
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'notify')

class EventSerializer(serializers.ModelSerializer):
    users = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ('id', 'name', 'meeting_time', 'description', 'place', 'users')

    def get_users(self, obj):
        return list(obj.participants.values_list('username', flat=True))
