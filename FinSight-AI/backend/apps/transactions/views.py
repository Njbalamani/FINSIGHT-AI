from datetime import timedelta, datetime
from decimal import Decimal
import csv, io
from django.db import transaction as db_transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Sum, Count, Q
from apps.core.permissions import role_permission
from .models import BankAccount, Transaction, TransactionFeature
from .serializers import BankAccountSerializer, TransactionSerializer, TransactionCreateSerializer
from apps.monitoring.services import evaluate_transaction_rules, update_customer_risk_profile
from apps.ml_engine.services import score_transaction
from .graph import build_transaction_graph

class BankAccountViewSet(viewsets.ModelViewSet):
    queryset = BankAccount.objects.select_related('customer').all().order_by('-created_at')
    serializer_class = BankAccountSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['customer','status','is_dormant','currency']
    search_fields = ['account_number','customer__first_name','customer__last_name','customer__business_name']

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related('sender','receiver','source_account','destination_account','features').all()
    permission_classes = [IsAuthenticated]
    filterset_fields = ['transaction_type','channel','status','is_suspicious','is_monitored','currency','sender','receiver']
    search_fields = ['transaction_id','reference','description','sender__customer_id','receiver__customer_id']
    ordering_fields = ['timestamp','amount','created_at']

    def get_serializer_class(self):
        if self.action in ['create','update','partial_update']:
            return TransactionCreateSerializer
        return TransactionSerializer

    def perform_create(self, serializer):
        txn = serializer.save()
        process_transaction(txn)

    @action(detail=False, methods=['post'], parser_classes=[MultiPartParser, FormParser], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','RISK_ANALYST')])
    def import_csv(self, request):
        f = request.FILES.get('file')
        if not f:
            return Response({'detail':'No file provided'}, status=400)
        decoded = f.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(decoded))
        required = {'transaction_id','amount','currency','timestamp','transaction_type','channel'}
        missing = required - set([c.strip() for c in (reader.fieldnames or [])])
        if missing:
            return Response({'detail': f'Missing columns: {sorted(missing)}'}, status=400)
        created = 0
        duplicates = 0
        errors = []
        for i, row in enumerate(reader, start=2):
            try:
                tid = row.get('transaction_id','').strip()
                if not tid:
                    errors.append({'line': i, 'error': 'transaction_id required'})
                    continue
                if Transaction.objects.filter(transaction_id=tid).exists():
                    duplicates += 1
                    continue
                ts = parse_datetime(row.get('timestamp','').strip())
                if ts is None:
                    ts = datetime.fromisoformat(row.get('timestamp').strip())
                if timezone.is_naive(ts):
                    ts = timezone.make_aware(ts)
                txn = Transaction.objects.create(
                    transaction_id=tid,
                    amount=Decimal(row['amount']),
                    currency=row.get('currency','USD').strip() or 'USD',
                    timestamp=ts,
                    transaction_type=row.get('transaction_type','TRANSFER').strip().upper(),
                    channel=row.get('channel','ONLINE').strip().upper(),
                    status=row.get('status','COMPLETED').strip().upper() or 'COMPLETED',
                    description=row.get('description','').strip(),
                    reference=row.get('reference','').strip(),
                    country_origin=row.get('country_origin','').strip(),
                    country_destination=row.get('country_destination','').strip(),
                    sender_id=row.get('sender_id') or None,
                    receiver_id=row.get('receiver_id') or None,
                    source_account_id=row.get('source_account_id') or None,
                    destination_account_id=row.get('destination_account_id') or None,
                )
                process_transaction(txn)
                created += 1
            except Exception as e:
                errors.append({'line': i, 'error': str(e)})
        return Response({'created': created, 'duplicates_skipped': duplicates, 'errors': errors[:50], 'error_count': len(errors)})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','RISK_ANALYST','AML_INVESTIGATOR')])
    def monitor(self, request, pk=None):
        txn = self.get_object()
        result = process_transaction(txn, force=True)
        return Response(result)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        qs = self.filter_queryset(self.get_queryset())
        agg = qs.aggregate(total_amount=Sum('amount'), count=Count('id'), suspicious=Count('id', filter=Q(is_suspicious=True)))
        return Response(agg)


def process_transaction(txn, force=False):
    # build features, run rules, run ML, update risk
    from .services import compute_features
    feat = compute_features(txn)
    rule_results = evaluate_transaction_rules(txn, feat)
    ml_result = score_transaction(txn, feat)
    txn.is_monitored = True
    txn.is_suspicious = bool(rule_results['triggered_count'] > 0 or (ml_result and ml_result.get('is_anomaly')))
    txn.save(update_fields=['is_monitored','is_suspicious','updated_at'])
    if txn.sender:
        update_customer_risk_profile(txn.sender)
    if txn.receiver:
        update_customer_risk_profile(txn.receiver)
    return {'transaction_id': txn.transaction_id, 'features': feat, 'rules': rule_results, 'ml': ml_result}


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def graph_view(request):
    customer_id = request.query_params.get('customer_id')
    depth = int(request.query_params.get('depth', 2))
    data = build_transaction_graph(customer_id=customer_id, depth=depth)
    return Response(data)


