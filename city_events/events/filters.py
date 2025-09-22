import django_filters
from .models import Event

class EventFilter(django_filters.FilterSet):
    meeting_time_after = django_filters.IsoDateTimeFilter(field_name='meeting_time', lookup_expr='gte')
    meeting_time_before = django_filters.IsoDateTimeFilter(field_name='meeting_time', lookup_expr='lte')
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')

    class Meta:
        model = Event
        fields = ['meeting_time_after', 'meeting_time_before', 'name']
