from django.db import models
from apps.core.models import TimeStampedModel
from apps.customers.models import Customer

class BankAccount(TimeStampedModel):
    account_number = models.CharField(max_length=64, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='bank_accounts')
    account_type = models.CharField(max_length=30, default='CHECKING')
    currency = models.CharField(max_length=10, default='USD')
    country = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, default='ACTIVE')
    opened_at = models.DateField(null=True, blank=True)
    is_dormant = models.BooleanField(default=False)

    def __str__(self):
        return self.account_number

class Transaction(TimeStampedModel):
    CHANNELS = [('ONLINE','Online'),('BRANCH','Branch'),('MOBILE','Mobile'),('ATM','ATM'),('WIRE','Wire'),('POS','POS')]
    TYPES = [('TRANSFER','Transfer'),('DEPOSIT','Deposit'),('WITHDRAWAL','Withdrawal'),('PAYMENT','Payment'),('CASH','Cash'),('INTERNATIONAL','International')]
    STATUS = [('PENDING','Pending'),('COMPLETED','Completed'),('FAILED','Failed'),('FLAGGED','Flagged')]

    transaction_id = models.CharField(max_length=64, unique=True)
    sender = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='sent_transactions')
    receiver = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='received_transactions')
    source_account = models.ForeignKey(BankAccount, null=True, blank=True, on_delete=models.SET_NULL, related_name='outgoing_transactions')
    destination_account = models.ForeignKey(BankAccount, null=True, blank=True, on_delete=models.SET_NULL, related_name='incoming_transactions')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    timestamp = models.DateTimeField()
    transaction_type = models.CharField(max_length=30, choices=TYPES)
    channel = models.CharField(max_length=20, choices=CHANNELS)
    status = models.CharField(max_length=20, choices=STATUS, default='COMPLETED')
    description = models.TextField(blank=True)
    reference = models.CharField(max_length=100, blank=True)
    country_origin = models.CharField(max_length=100, blank=True)
    country_destination = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    is_monitored = models.BooleanField(default=False)
    is_suspicious = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=['transaction_id']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['amount']),
            models.Index(fields=['is_suspicious']),
        ]
        ordering = ['-timestamp']

    def __str__(self):
        return self.transaction_id

class TransactionFeature(TimeStampedModel):
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name='features')
    sender_txn_count_24h = models.IntegerField(default=0)
    sender_total_24h = models.FloatField(default=0)
    sender_avg_amount_30d = models.FloatField(default=0)
    amount_to_avg_ratio = models.FloatField(default=0)
    is_cross_border = models.BooleanField(default=False)
    is_high_risk_country = models.BooleanField(default=False)
    receiver_txn_count_24h = models.IntegerField(default=0)
    hour_of_day = models.IntegerField(default=0)
    day_of_week = models.IntegerField(default=0)
    is_round_amount = models.BooleanField(default=False)
    velocity_score = models.FloatField(default=0)
