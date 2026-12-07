from django.contrib import admin
from .models import MonitoringRule, MonitoringResult, AMLAlert, RiskAssessment, WatchlistEntry
admin.site.register([MonitoringRule, MonitoringResult, AMLAlert, RiskAssessment, WatchlistEntry])
