from django.contrib import admin
from .models import Customer, CustomerDocument, KYCRecord, KYCVerificationHistory, BeneficialOwner, RiskProfile
admin.site.register([Customer, CustomerDocument, KYCRecord, KYCVerificationHistory, BeneficialOwner, RiskProfile])
