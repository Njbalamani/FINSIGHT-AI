from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import InvestigationCase, CaseAssignment, InvestigationNote, EvidenceDocument, CaseStatusHistory, CaseTransaction

User = get_user_model()

class CaseStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.username', read_only=True)
    class Meta: model = CaseStatusHistory; fields = '__all__'

class CaseAssignmentSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.username', read_only=True)
    class Meta: model = CaseAssignment; fields = '__all__'

class InvestigationNoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    class Meta:
        model = InvestigationNote
        fields = '__all__'
        read_only_fields = ['author']

class EvidenceDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.username', read_only=True)
    class Meta:
        model = EvidenceDocument
        fields = '__all__'
        read_only_fields = ['uploaded_by','original_name']

class CaseTransactionSerializer(serializers.ModelSerializer):
    transaction_id_str = serializers.CharField(source='transaction.transaction_id', read_only=True)
    amount = serializers.DecimalField(source='transaction.amount', max_digits=18, decimal_places=2, read_only=True)
    timestamp = serializers.DateTimeField(source='transaction.timestamp', read_only=True)
    class Meta: model = CaseTransaction; fields = '__all__'

class InvestigationCaseSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    alert_title = serializers.CharField(source='alert.title', read_only=True)
    notes = InvestigationNoteSerializer(many=True, read_only=True)
    evidence = EvidenceDocumentSerializer(many=True, read_only=True)
    assignments = CaseAssignmentSerializer(many=True, read_only=True)
    status_history = CaseStatusHistorySerializer(many=True, read_only=True)
    case_transactions = CaseTransactionSerializer(many=True, read_only=True)
    class Meta:
        model = InvestigationCase
        fields = '__all__'
        read_only_fields = ['created_by','closed_at']

class CaseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvestigationCase
        fields = '__all__'
        read_only_fields = ['created_by','closed_at']
