from django.contrib import admin
from .models import BankAccount, Transaction, TransactionFeature
admin.site.register([BankAccount, Transaction, TransactionFeature])
