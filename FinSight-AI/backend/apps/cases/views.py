from django.utils import timezone
from django.db import transaction as db_tx
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.conf import settings
from apps.core.permissions import role_permission
from .models import InvestigationCase, CaseAssignment, InvestigationNote, EvidenceDocument, CaseStatusHistory, CaseTransaction
from .serializers import (InvestigationCaseSerializer, CaseCreateSerializer, CaseAssignmentSerializer,
    InvestigationNoteSerializer, EvidenceDocumentSerializer, CaseTransactionSerializer)

class InvestigationCaseViewSet(viewsets.ModelViewSet):
    queryset = InvestigationCase.objects.select_related('customer','alert','created_by','assigned_to').prefetch_related('notes','evidence','assignments','status_history','case_transactions__transaction').all()
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status','priority','assigned_to','customer']
    search_fields = ['case_id','title','description','customer__customer_id','customer__first_name','customer__last_name']

    def get_serializer_class(self):
        if self.action in ['create','update','partial_update']:
            return CaseCreateSerializer
        return InvestigationCaseSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','AML_INVESTIGATOR')])
    def assign(self, request, pk=None):
        case = self.get_object()
        user_id = request.data.get('assigned_to')
        note = request.data.get('note','')
        from django.contrib.auth import get_user_model
        User = get_user_model()
        assignee = User.objects.filter(id=user_id).first()
        if not assignee:
            return Response({'detail':'assigned_to user not found'}, status=400)
        prev = case.status
        case.assigned_to = assignee
        if case.status == 'NEW':
            case.status = 'ASSIGNED'
        case.save()
        CaseAssignment.objects.create(case=case, assigned_to=assignee, assigned_by=request.user, note=note)
        if prev != case.status:
            CaseStatusHistory.objects.create(case=case, previous_status=prev, new_status=case.status, changed_by=request.user, note='Auto status change on assignment')
        return Response(InvestigationCaseSerializer(case).data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','AML_INVESTIGATOR')])
    def update_status(self, request, pk=None):
        case = self.get_object()
        new_status = request.data.get('status')
        note = request.data.get('note','')
        if new_status not in dict(InvestigationCase.STATUS):
            return Response({'detail':'Invalid status'}, status=400)
        prev = case.status
        case.status = new_status
        if new_status in ['CLOSED','FALSE_POSITIVE']:
            case.closed_at = timezone.now()
        case.final_decision = request.data.get('final_decision', case.final_decision)
        case.risk_assessment_summary = request.data.get('risk_assessment_summary', case.risk_assessment_summary)
        case.save()
        CaseStatusHistory.objects.create(case=case, previous_status=prev, new_status=new_status, changed_by=request.user, note=note)
        return Response(InvestigationCaseSerializer(case).data)

    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        case = self.get_object()
        content = request.data.get('content','').strip()
        if not content:
            return Response({'detail':'content is required'}, status=400)
        note = InvestigationNote.objects.create(case=case, author=request.user, content=content, is_internal=bool(request.data.get('is_internal', True)))
        return Response(InvestigationNoteSerializer(note).data, status=201)

    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def add_evidence(self, request, pk=None):
        case = self.get_object()
        f = request.FILES.get('file')
        if not f:
            return Response({'detail':'file is required'}, status=400)
        ext = ('.' + f.name.split('.')[-1].lower()) if '.' in f.name else ''
        allowed = settings.FINSIGHT['ALLOWED_EVIDENCE_EXTENSIONS']
        if ext not in allowed:
            return Response({'detail': f'File type not allowed. Allowed: {allowed}'}, status=400)
        if f.size > settings.FINSIGHT['EVIDENCE_MAX_BYTES']:
            return Response({'detail':'File too large (max 10MB)'}, status=400)
        ev = EvidenceDocument.objects.create(case=case, uploaded_by=request.user, file=f, original_name=f.name, description=request.data.get('description',''))
        return Response(EvidenceDocumentSerializer(ev).data, status=201)

    @action(detail=True, methods=['post'])
    def add_transaction(self, request, pk=None):
        case = self.get_object()
        txn_id = request.data.get('transaction_id')
        from apps.transactions.models import Transaction
        txn = Transaction.objects.filter(id=txn_id).first()
        if not txn:
            return Response({'detail':'Transaction not found'}, status=404)
        obj, created = CaseTransaction.objects.get_or_create(case=case, transaction=txn, defaults={'note': request.data.get('note','')})
        if not created:
            return Response({'detail':'Transaction already linked'}, status=200)
        return Response(CaseTransactionSerializer(obj).data, status=201)

class EvidenceDocumentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EvidenceDocument.objects.select_related('case','uploaded_by').all().order_by('-created_at')
    serializer_class = EvidenceDocumentSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN','COMPLIANCE_OFFICER','AML_INVESTIGATOR','AUDITOR')]
    filterset_fields = ['case']
