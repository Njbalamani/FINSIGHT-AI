from django.db import models
from apps.core.models import TimeStampedModel

class Customer(TimeStampedModel):
    CUSTOMER_TYPES = [('INDIVIDUAL', 'Individual'), ('BUSINESS', 'Business')]
    customer_id = models.CharField(max_length=32, unique=True)
    customer_type = models.CharField(max_length=20, choices=CUSTOMER_TYPES, default='INDIVIDUAL')
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    business_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    national_id_masked = models.CharField(max_length=64, blank=True)
    occupation = models.CharField(max_length=120, blank=True)
    source_of_funds = models.CharField(max_length=255, blank=True)
    is_pep = models.BooleanField(default=False)
    pep_details = models.TextField(blank=True)
    sanctions_status = models.CharField(max_length=32, default='NOT_SCREENED', choices=[('NOT_SCREENED','Not Screened'),('CLEAR','Clear'),('MATCH_REVIEW','Match Review'),('CONFIRMED_MATCH','Confirmed Match')])
    sanctions_notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=['customer_id']), models.Index(fields=['last_name','first_name']), models.Index(fields=['is_pep'])]

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        if self.customer_type == 'BUSINESS' and self.business_name:
            return self.business_name
        return f"{self.first_name} {self.last_name}".strip() or self.customer_id

class CustomerDocument(TimeStampedModel):
    DOC_TYPES = [('PASSPORT','Passport'),('NATIONAL_ID','National ID'),('DRIVERS_LICENSE','Drivers License'),('UTILITY_BILL','Utility Bill'),('INCORPORATION','Incorporation Doc'),('OTHER','Other')]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=40, choices=DOC_TYPES)
    document_number_masked = models.CharField(max_length=64, blank=True)
    file = models.FileField(upload_to='documents/', null=True, blank=True)
    issued_country = models.CharField(max_length=100, blank=True)
    expires_at = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

class KYCRecord(TimeStampedModel):
    STATUS_CHOICES = [('PENDING','Pending'),('IN_REVIEW','In Review'),('VERIFIED','Verified'),('REJECTED','Rejected'),('EXPIRED','Expired')]
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, related_name='kyc_record')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    verification_level = models.CharField(max_length=20, default='BASIC', choices=[('BASIC','Basic'),('STANDARD','Standard'),('ENHANCED','Enhanced')])
    verified_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL, related_name='kyc_verifications')
    verified_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateField(null=True, blank=True)
    risk_notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return f"KYC {self.customer_id} {self.status}"

class KYCVerificationHistory(TimeStampedModel):
    kyc_record = models.ForeignKey(KYCRecord, on_delete=models.CASCADE, related_name='history')
    previous_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey('accounts.User', null=True, blank=True, on_delete=models.SET_NULL)
    notes = models.TextField(blank=True)

class BeneficialOwner(TimeStampedModel):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='beneficial_owners')
    full_name = models.CharField(max_length=200)
    ownership_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_pep = models.BooleanField(default=False)
    national_id_masked = models.CharField(max_length=64, blank=True)
    notes = models.TextField(blank=True)

class RiskProfile(TimeStampedModel):
    LEVELS = [('LOW','Low'),('MEDIUM','Medium'),('HIGH','High'),('CRITICAL','Critical')]
    customer = models.OneToOneField(Customer, on_delete=models.CASCADE, related_name='risk_profile')
    risk_level = models.CharField(max_length=20, choices=LEVELS, default='LOW')
    risk_score = models.FloatField(default=0.0)
    reason_summary = models.JSONField(default=list, blank=True)
    last_assessed_at = models.DateTimeField(null=True, blank=True)
    manual_override = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.customer_id} {self.risk_level} ({self.risk_score})"
