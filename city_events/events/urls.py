from django.urls import path
from .views import UsersView, EventsListCreateView, EventDetailView, subscribe_event, MyEventsList

urlpatterns = [
    path('api/users', UsersView.as_view(), name='users'),
    path('api/events', EventsListCreateView.as_view(), name='events'),
    path('api/events/<int:pk>/', EventDetailView.as_view(), name='event-detail'),
    path('api/event/<int:pk>', subscribe_event, name='event-subscribe'),
    path('api/events/my', MyEventsList.as_view(), name='events-my'),
]
