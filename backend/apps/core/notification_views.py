from rest_framework import viewsets, decorators, response, permissions
from django.db.models import Q
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Notification.objects.all().order_by('-created_at')
        if self.request.user.is_superuser:
            return qs
        return qs.filter(Q(user=self.request.user) | Q(user__isnull=True))


    @decorators.action(detail=False, methods=['get'])
    def unread_count(self, request):
        qs = self.get_queryset().filter(is_read=False)
        return response.Response({'count': qs.count()})

    @decorators.action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        n = self.get_object()
        n.is_read = True
        n.save(update_fields=['is_read', 'updated_at'])
        return response.Response(NotificationSerializer(n).data)

    @decorators.action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return response.Response({'detail': 'ok'})
