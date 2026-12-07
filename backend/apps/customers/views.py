from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import role_permission
from .models import Customer, CustomerDocument, KYCRecord, KYCVerificationHistory, BeneficialOwner, RiskProfile
from .serializers import (CustomerSerializer, CustomerCreateSerializer, CustomerDocumentSerializer,
    KYCRecordSerializer, BeneficialOwnerSerializer, RiskProfileSerializer)

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('risk_profile','kyc_record').prefetch_related('beneficial_owners','documents').all().order_by('-created_at')
    permission_classes = [IsAuthenticated]
    filterset_fields = ['customer_type','is_pep','sanctions_status','is_active','risk_profile__risk_level','kyc_record__status']
    search_fields = ['customer_id','first_name','last_name','business_name','email','phone']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return CustomerCreateSerializer
        return CustomerSerializer

    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy']:
            return [IsAuthenticated(), role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','KYC_OFFICER')()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        c = self.get_object()
        from apps.transactions.models import Transaction
        from apps.monitoring.models import AMLAlert
        txns = Transaction.objects.filter(sender=c) | Transaction.objects.filter(receiver=c)
        alerts = AMLAlert.objects.filter(customer=c)
        return Response({
            'customer': CustomerSerializer(c).data,
            'stats': {
                'transaction_count': txns.distinct().count(),
                'alert_count': alerts.count(),
                'open_alerts': alerts.exclude(status__in=['CLOSED','FALSE_POSITIVE']).count(),
            }
        })

class CustomerDocumentViewSet(viewsets.ModelViewSet):
    queryset = CustomerDocument.objects.select_related('customer').all().order_by('-created_at')
    serializer_class = CustomerDocumentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['customer','doc_type']

    def get_permissions(self):
        if self.action in ['create','update','partial_update','destroy']:
            return [IsAuthenticated(), role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','KYC_OFFICER')()]
        return [IsAuthenticated()]

class KYCRecordViewSet(viewsets.ModelViewSet):
    queryset = KYCRecord.objects.select_related('customer','verified_by').prefetch_related('history').all().order_by('-updated_at')
    serializer_class = KYCRecordSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status','verification_level']
    search_fields = ['customer__customer_id','customer__first_name','customer__last_name','customer__business_name']

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','KYC_OFFICER')])
    def update_status(self, request, pk=None):
        kyc = self.get_object()
        new_status = request.data.get('status')
        notes = request.data.get('notes','')
        if new_status not in dict(KYCRecord.STATUS_CHOICES):
            return Response({'detail':'Invalid status'}, status=400)
        prev = kyc.status
        kyc.status = new_status
        if new_status == 'VERIFIED':
            kyc.verified_by = request.user
            kyc.verified_at = timezone.now()
        if new_status == 'REJECTED':
            kyc.rejection_reason = notes
        if notes:
            kyc.risk_notes = notes
        kyc.save()
        KYCVerificationHistory.objects.create(kyc_record=kyc, previous_status=prev, new_status=new_status, changed_by=request.user, notes=notes)
        return Response(KYCRecordSerializer(kyc).data)

class BeneficialOwnerViewSet(viewsets.ModelViewSet):
    queryset = BeneficialOwner.objects.select_related('customer').all()
    serializer_class = BeneficialOwnerSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['customer','is_pep']

class RiskProfileViewSet(viewsets.ModelViewSet):
    queryset = RiskProfile.objects.select_related('customer').all().order_by('-risk_score')
    serializer_class = RiskProfileSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['risk_level','manual_override']
    search_fields = ['customer__customer_id','customer__first_name','customer__last_name','customer__business_name']

