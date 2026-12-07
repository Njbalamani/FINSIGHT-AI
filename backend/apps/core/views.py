from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from apps.customers.models import Customer, KYCRecord
from apps.transactions.models import Transaction
from apps.monitoring.models import AMLAlert
from apps.cases.models import InvestigationCase
from apps.ml_engine.models import ModelVersion

@api_view(['GET'])
@permission_classes([AllowAny])
def health(request):
    return Response({'status': 'ok', 'service': 'finsight-ai'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    now = timezone.now()
    last_30 = now - timedelta(days=30)
    txn_qs = Transaction.objects.all()
    alerts = AMLAlert.objects.all()
    cases = InvestigationCase.objects.all()
    kyc = KYCRecord.objects.all()

    volume_by_day = (
        txn_qs.filter(timestamp__gte=last_30)
        .extra(select={'day': "date(timestamp)"})
        .values('day')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('day')
    )
    alert_trends = (
        alerts.filter(created_at__gte=last_30)
        .extra(select={'day': "date(created_at)"})
        .values('day')
        .annotate(count=Count('id'))
        .order_by('day')
    )
    rule_dist = alerts.values('rule__name').annotate(count=Count('id')).order_by('-count')[:10]
    active_model = ModelVersion.objects.filter(is_active=True).order_by('-trained_at').first()

    high_risk_open_alerts = alerts.filter(severity__in=['HIGH','CRITICAL']).exclude(status__in=['CLOSED','FALSE_POSITIVE']).count()
    avg_case_resolution_hours = None
    closed = cases.filter(closed_at__isnull=False)
    if closed.exists():
        total = 0
        n = 0
        for c in closed.only('created_at','closed_at')[:500]:
            total += (c.closed_at - c.created_at).total_seconds()/3600
            n += 1
        if n: avg_case_resolution_hours = round(total/n, 2)

    return Response({
        'totals': {
            'customers': Customer.objects.count(),
            'transactions': txn_qs.count(),
            'transactions_monitored': txn_qs.filter(is_monitored=True).count(),
            'alerts_generated': alerts.count(),
            'open_investigations': cases.exclude(status__in=['CLOSED', 'FALSE_POSITIVE']).count(),
            'high_risk_customers': Customer.objects.filter(risk_profile__risk_level__in=['HIGH', 'CRITICAL']).count(),
            'high_risk_open_alerts': high_risk_open_alerts,
            'avg_case_resolution_hours': avg_case_resolution_hours,
        },
        'kyc_status': {
            'verified': kyc.filter(status='VERIFIED').count(),
            'pending': kyc.filter(status='PENDING').count(),
            'rejected': kyc.filter(status='REJECTED').count(),
            'expired': kyc.filter(status='EXPIRED').count(),
        },
        'transaction_volume_30d': list(volume_by_day),
        'alert_trends_30d': list(alert_trends),
        'rule_distribution': [{'rule': r['rule__name'] or 'ML/Other', 'count': r['count']} for r in rule_dist],
        'model_performance': {
            'active_model': active_model.name if active_model else None,
            'version': active_model.version if active_model else None,
            'metrics': active_model.metrics if active_model else {},
            'trained_at': active_model.trained_at if active_model else None,
        },
    })
