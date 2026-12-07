from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import role_permission
from .models import AuditLog, SecurityEvent
from .serializers import AuditLogSerializer, SecurityEventSerializer

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('actor').all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN','AUDITOR','COMPLIANCE_OFFICER')]
    filterset_fields = ['action','entity_type','actor__username']
    search_fields = ['description','entity_type','entity_id','actor__username']

class SecurityEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SecurityEvent.objects.select_related('user').all()
    serializer_class = SecurityEventSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN','AUDITOR')]
    filterset_fields = ['event_type','severity']
