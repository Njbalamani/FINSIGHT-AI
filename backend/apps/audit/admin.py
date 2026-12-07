from django.contrib import admin
from .models import AuditLog, SecurityEvent
admin.site.register([AuditLog, SecurityEvent])
