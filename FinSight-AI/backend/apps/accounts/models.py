from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.core.models import TimeStampedModel

class Role(TimeStampedModel):
    NAME_CHOICES = [
        ('SUPER_ADMIN', 'Super Administrator'),
        ('COMPLIANCE_OFFICER', 'Compliance Officer'),
        ('AML_INVESTIGATOR', 'AML Investigator'),
        ('RISK_ANALYST', 'Risk Analyst'),
        ('KYC_OFFICER', 'KYC Officer'),
        ('AUDITOR', 'Auditor'),
    ]
    name = models.CharField(max_length=64, choices=NAME_CHOICES, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Permission(TimeStampedModel):
    code = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)
    roles = models.ManyToManyField(Role, related_name='permissions', blank=True)

    def __str__(self):
        return self.code

class User(AbstractUser, TimeStampedModel):
    role = models.ForeignKey(Role, on_delete=models.PROTECT, null=True, blank=True, related_name='users')
    department = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    is_active_session = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return self.username

class LoginHistory(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    success = models.BooleanField(default=False)
    failure_reason = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['-created_at']

class UserSession(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=255, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    logged_out_at = models.DateTimeField(null=True, blank=True)
