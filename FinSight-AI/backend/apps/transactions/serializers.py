from rest_framework import serializers
from .models import BankAccount, Transaction, TransactionFeature
from apps.customers.serializers import CustomerSerializer

class BankAccountSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    class Meta:
        model = BankAccount
        fields = '__all__'

class TransactionFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionFeature
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.display_name', read_only=True)
    receiver_name = serializers.CharField(source='receiver.display_name', read_only=True)
    source_account_number = serializers.CharField(source='source_account.account_number', read_only=True)
    destination_account_number = serializers.CharField(source='destination_account.account_number', read_only=True)
    features = TransactionFeatureSerializer(read_only=True)
    class Meta:
        model = Transaction
        fields = '__all__'

class TransactionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

class BulkTransactionImportSerializer(serializers.Serializer):
    file = serializers.FileField()
