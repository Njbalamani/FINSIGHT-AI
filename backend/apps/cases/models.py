from django.db import models
from apps.core.models import TimeStampedModel
from apps.customers.models import Customer
from apps.transactions.models import Transaction
from apps.monitoring.models import AMLAlert

class InvestigationCase(TimeStampedModel):
    STATUS = [('NEW','New'),('ASSIGNED','Assigned'),('UNDER_INVESTIGATION','Under Investigation'),('ESCALATED','Escalated'),('AWAITING_REVIEW','Awaiting Review'),('CLOSED','Closed'),('FALSE_POSITIVE','False Positive')]
    PRIORITY = [('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('CRITICAL','Critical')]
    case_id = models.CharField(max_length=40, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS, default='NEW')
    priority = models.CharField(max_length=20, choices=PRIORITY, default='MEDIUM')
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='cases')
    alert = models.ForeignKey(AMLAlert, null=True, blank=True, on_delete=models.SET_NULL, related_name='cases')
    created_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='created_cases')
    assigned_to = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_cases')
    due_date = models.DateField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    final_decision = models.TextField(blank=True)
    risk_assessment_summary = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

class CaseTransaction(TimeStampedModel):
    case = models.ForeignKey(InvestigationCase, on_delete=models.CASCADE, related_name='case_transactions')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='case_links')
    note = models.CharField(max_length=255, blank=True)
    class Meta:
        unique_together = ('case','transaction')

class CaseAssignment(TimeStampedModel):
    case = models.ForeignKey(InvestigationCase, on_delete=models.CASCADE, related_name='assignments')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='case_assignments')
    assigned_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='made_assignments')
    note = models.TextField(blank=True)

class InvestigationNote(TimeStampedModel):
    case = models.ForeignKey(InvestigationCase, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    content = models.TextField()
    is_internal = models.BooleanField(default=True)

class EvidenceDocument(TimeStampedModel):
    case = models.ForeignKey(InvestigationCase, on_delete=models.CASCADE, related_name='evidence')
    uploaded_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    file = models.FileField(upload_to='evidence/')
    original_name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

class CaseStatusHistory(TimeStampedModel):
    case = models.ForeignKey(InvestigationCase, on_delete=models.CASCADE, related_name='status_history')
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    note = models.TextField(blank=True)
