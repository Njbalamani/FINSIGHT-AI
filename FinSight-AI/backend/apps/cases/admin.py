from django.contrib import admin
from .models import InvestigationCase, CaseAssignment, InvestigationNote, EvidenceDocument, CaseStatusHistory, CaseTransaction
admin.site.register([InvestigationCase, CaseAssignment, InvestigationNote, EvidenceDocument, CaseStatusHistory, CaseTransaction])
