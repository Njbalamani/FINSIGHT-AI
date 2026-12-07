from django.db import models
from apps.core.models import TimeStampedModel

class AuditLog(TimeStampedModel):
    actor = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='audit_logs')
    action = models.CharField(max_length=100)
    entity_type = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['action']), models.Index(fields=['entity_type','entity_id'])]

class SecurityEvent(TimeStampedModel):
    event_type = models.CharField(max_length=100)
    severity = models.CharField(max_length=20, default='INFO')
    user = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-created_at']
