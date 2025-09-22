from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes

from .models import Event
from .serializers import RegisterSerializer, UserSerializer, EventSerializer
from .filters import EventFilter

from rest_framework.permissions import AllowAny, IsAdminUser

# Users view: POST register (AllowAny), GET list (admin)
from django.contrib.auth import get_user_model
User = get_user_model()

class UsersView(APIView):
    def get_permissions(self):
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAdminUser()]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    def get(self, request):
        users = User.objects.all().order_by('id')
        return Response(UserSerializer(users, many=True).data)

# Events list + create
class EventsListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    filterset_class = EventFilter
    search_fields = ['name', 'description']
    ordering_fields = ['meeting_time', 'name']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]

    @method_decorator(cache_page(60 * 5))  # cache entire view for 5 minutes
    def list(self, request, *args, **kwargs):
        now = timezone.now()
        qs = Event.objects.filter(meeting_time__gt=now).order_by('meeting_time')
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        # admins only (checked by permissions)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = serializer.save()
        # notify_new_event task will be triggered by post_save signal to keep separation
        return Response(self.get_serializer(event).data, status=status.HTTP_201_CREATED)

# detail + admin edits
class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAdminUser()]
        return [AllowAny()]

# subscribe to event
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def subscribe_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.meeting_time <= timezone.now():
        return Response({'detail': 'Нельзя подписаться на начавшееся/прошедшее событие.'}, status=status.HTTP_400_BAD_REQUEST)
    if not event.participants.filter(id=request.user.id).exists():
        event.participants.add(request.user)
    return Response(EventSerializer(event).data)

# my events
class MyEventsList(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Event.objects.filter(participants=self.request.user).order_by('meeting_time')
