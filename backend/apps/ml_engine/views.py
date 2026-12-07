from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from apps.core.permissions import role_permission
from .models import AIModel, ModelVersion, ModelPrediction
from .serializers import AIModelSerializer, ModelVersionSerializer, ModelPredictionSerializer
from .services import train_model, score_transaction, get_active_model_version
from apps.transactions.models import Transaction
from apps.transactions.services import compute_features

class AIModelViewSet(viewsets.ModelViewSet):
    queryset = AIModel.objects.all().order_by('-created_at')
    serializer_class = AIModelSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy','train']:
            return [IsAuthenticated(), role_permission('SUPER_ADMIN','RISK_ANALYST')()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','RISK_ANALYST')])
    def train(self, request):
        model_type = request.data.get('model_type', 'ISOLATION_FOREST')
        name = request.data.get('name')
        try:
            mv = train_model(model_type=model_type, name=name)
        except Exception as e:
            return Response({'detail': str(e)}, status=400)
        return Response(ModelVersionSerializer(mv).data, status=201)

class ModelVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ModelVersion.objects.select_related('model').all()
    serializer_class = ModelVersionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['model','is_active','model__model_type']

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','RISK_ANALYST')])
    def activate(self, request, pk=None):
        mv = self.get_object()
        ModelVersion.objects.filter(model=mv.model, is_active=True).update(is_active=False)
        mv.is_active = True
        mv.save(update_fields=['is_active'])
        return Response(ModelVersionSerializer(mv).data)

class ModelPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ModelPrediction.objects.select_related('model_version__model','transaction','customer').all()
    serializer_class = ModelPredictionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_anomaly','risk_category','model_version','customer']

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','RISK_ANALYST','COMPLIANCE_OFFICER','AML_INVESTIGATOR')])
    def score_transaction(self, request):
        txn_id = request.data.get('transaction_id')
        if not txn_id:
            return Response({'detail':'transaction_id is required'}, status=400)
        txn = Transaction.objects.filter(id=txn_id).first() or Transaction.objects.filter(transaction_id=txn_id).first()
        if not txn:
            return Response({'detail':'Transaction not found'}, status=404)
        features = compute_features(txn)
        result = score_transaction(txn, features)
        if not result:
            return Response({'detail':'No active model available'}, status=400)
        return Response(result)

    @action(detail=False, methods=['get'])
    def active_model(self, request):
        mv = get_active_model_version()
        if not mv:
            return Response({'detail':'No active model'}, status=404)
        return Response(ModelVersionSerializer(mv).data)
