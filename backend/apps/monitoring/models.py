from django.db import models
from apps.core.models import TimeStampedModel
from apps.transactions.models import Transaction
from apps.customers.models import Customer

class MonitoringRule(TimeStampedModel):
    SEVERITIES = [('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('CRITICAL','Critical')]
    RULE_TYPES = [
        ('LARGE_AMOUNT','Unusually large transaction'),
        ('RAPID_REPEAT','Rapid repeated transactions'),
        ('STRUCTURING','Structuring / smurfing'),
        ('HIGH_FREQUENCY','Unusual frequency'),
        ('CIRCULAR','Circular transaction pattern'),
        ('DORMANT_ACTIVITY','Dormant account activity'),
        ('CROSS_BORDER','Unusual cross-border activity'),
        ('BEHAVIOR_CHANGE','Sudden behavior change'),
        ('HIGH_RISK_COUNTERPARTY','High-risk counterparty'),
        ('UNUSUAL_ACCOUNT_TRANSFER','Unusual account-to-account transfer'),
        ('WATCHLIST_MATCH','Watchlist match'),
    ]
    rule_id = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField()
    rule_type = models.CharField(max_length=50, choices=RULE_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITIES, default='MEDIUM')
    threshold = models.JSONField(default=dict, blank=True)
    is_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.rule_id} {self.name}"

class MonitoringResult(TimeStampedModel):
    rule = models.ForeignKey(MonitoringRule, on_delete=models.CASCADE, related_name='results')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='monitoring_results')
    triggered = models.BooleanField(default=False)
    severity = models.CharField(max_length=20, default='MEDIUM')
    explanation = models.TextField(blank=True)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [models.Index(fields=['triggered']), models.Index(fields=['created_at'])]

class AMLAlert(TimeStampedModel):
    STATUS = [('NEW','New'),('ASSIGNED','Assigned'),('UNDER_INVESTIGATION','Under Investigation'),('ESCALATED','Escalated'),('CLOSED','Closed'),('FALSE_POSITIVE','False Positive')]
    SEVERITIES = [('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('CRITICAL','Critical')]
    SOURCE = [('RULE','Rule'),('ML','ML'),('HYBRID','Hybrid')]
    alert_id = models.CharField(max_length=40, unique=True)
    transaction = models.ForeignKey(Transaction, null=True, blank=True, on_delete=models.SET_NULL, related_name='alerts')
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='alerts')
    rule = models.ForeignKey(MonitoringRule, null=True, blank=True, on_delete=models.SET_NULL, related_name='alerts')
    source = models.CharField(max_length=10, choices=SOURCE, default='RULE')
    severity = models.CharField(max_length=20, choices=SEVERITIES, default='MEDIUM')
    status = models.CharField(max_length=30, choices=STATUS, default='NEW')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    risk_score = models.FloatField(default=0)

class RiskAssessment(TimeStampedModel):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='risk_assessments')
    assessed_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    risk_level = models.CharField(max_length=20)
    risk_score = models.FloatField()
    factors = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)

class WatchlistEntry(TimeStampedModel):
    ENTRY_TYPES = [('NAME','Name'),('ACCOUNT','Account'),('COUNTRY','Country'),('CUSTOMER_ID','Customer ID'),('KEYWORD','Keyword')]
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES)
    value = models.CharField(max_length=255)
    reason = models.TextField(blank=True)
    risk_level = models.CharField(max_length=20, default='HIGH')
    is_active = models.BooleanField(default=True)
    source = models.CharField(max_length=100, default='INTERNAL_DEMO')
    added_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.entry_type}:{self.value}"
