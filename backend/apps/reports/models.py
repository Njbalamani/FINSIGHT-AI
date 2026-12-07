from django.db import models
from apps.core.models import TimeStampedModel

class ComplianceReport(TimeStampedModel):
    REPORT_TYPES = [
        ('AML_ALERTS','AML Alert Report'),
        ('CUSTOMER_RISK','Customer Risk Report'),
        ('TRANSACTION_MONITORING','Transaction Monitoring Report'),
        ('INVESTIGATION_SUMMARY','Investigation Summary'),
        ('KYC_COMPLIANCE','KYC Compliance Report'),
        ('SAR_REVIEW','Suspicious Activity Review Report'),
    ]
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    generated_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    parameters = models.JSONField(default=dict, blank=True)
    summary = models.JSONField(default=dict, blank=True)
    file = models.FileField(upload_to='reports/', null=True, blank=True)
    file_format = models.CharField(max_length=10, default='PDF')
    is_internal = models.BooleanField(default=True)
    note = models.CharField(max_length=255, default='Internal investigation output - not an official regulatory filing')
