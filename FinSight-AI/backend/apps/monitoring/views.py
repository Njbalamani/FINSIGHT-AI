from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import role_permission
from .models import MonitoringRule, MonitoringResult, AMLAlert, RiskAssessment, WatchlistEntry
from .serializers import MonitoringRuleSerializer, MonitoringResultSerializer, AMLAlertSerializer, RiskAssessmentSerializer, WatchlistEntrySerializer
from .services import seed_default_rules

class MonitoringRuleViewSet(viewsets.ModelViewSet):
    queryset = MonitoringRule.objects.all().order_by('rule_id')
    serializer_class = MonitoringRuleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['rule_type','severity','is_enabled']
    search_fields = ['rule_id','name','description']

    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy']:
            return [IsAuthenticated(), role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER')()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER')])
    def seed_defaults(self, request):
        seed_default_rules()
        return Response({'detail':'Default rules ensured', 'count': MonitoringRule.objects.count()})

class MonitoringResultViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MonitoringResult.objects.select_related('rule','transaction').all().order_by('-created_at')
    serializer_class = MonitoringResultSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['triggered','severity','rule','transaction']

class AMLAlertViewSet(viewsets.ModelViewSet):
    queryset = AMLAlert.objects.select_related('customer','transaction','rule').all().order_by('-created_at')
    serializer_class = AMLAlertSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status','severity','source','customer','rule']
    search_fields = ['alert_id','title','description','customer__customer_id']

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        alert = self.get_object()
        s = request.data.get('status')
        if s not in dict(AMLAlert.STATUS):
            return Response({'detail':'Invalid status'}, status=400)
        alert.status = s
        alert.save(update_fields=['status','updated_at'])
        return Response(AMLAlertSerializer(alert).data)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        qs = AMLAlert.objects.all()
        return Response({
            'total': qs.count(),
            'open': qs.exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(),
            'critical_open': qs.filter(severity='CRITICAL').exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(),
            'high_open': qs.filter(severity='HIGH').exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(),
        })

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','AML_INVESTIGATOR')])
    def create_case(self, request, pk=None):
        alert = self.get_object()
        from apps.cases.models import InvestigationCase, CaseTransaction
        from uuid import uuid4
        existing = alert.cases.first()
        if existing:
            return Response({'detail':'Case already exists','case_id': existing.id})
        case = InvestigationCase.objects.create(
            case_id=f"CASE-{uuid4().hex[:10].upper()}",
            title=f"Investigation: {alert.title}",
            description=alert.description,
            status='NEW',
            priority='HIGH' if alert.severity in ['HIGH','CRITICAL'] else 'MEDIUM',
            customer=alert.customer,
            alert=alert,
            created_by=request.user,
        )
        if alert.transaction_id:
            CaseTransaction.objects.create(case=case, transaction_id=alert.transaction_id, note='Linked from alert')
        return Response({'detail':'Case created','case_id': case.id, 'case_db_id': case.id})

class RiskAssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RiskAssessment.objects.select_related('customer','assessed_by').all().order_by('-created_at')
    serializer_class = RiskAssessmentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['customer','risk_level']

class WatchlistEntryViewSet(viewsets.ModelViewSet):
    queryset = WatchlistEntry.objects.select_related('added_by').all()
    serializer_class = WatchlistEntrySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['entry_type','is_active','risk_level']
    search_fields = ['value','reason','source']

    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)

