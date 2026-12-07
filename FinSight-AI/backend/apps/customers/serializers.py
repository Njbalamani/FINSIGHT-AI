from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Customer, CustomerDocument, KYCRecord, KYCVerificationHistory, BeneficialOwner, RiskProfile

User = get_user_model()

class RiskProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskProfile
        fields = '__all__'
        read_only_fields = ['customer', 'last_assessed_at']

class BeneficialOwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = BeneficialOwner
        fields = '__all__'

class CustomerDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerDocument
        fields = '__all__'

class KYCVerificationHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.username', read_only=True)
    class Meta:
        model = KYCVerificationHistory
        fields = '__all__'

class KYCRecordSerializer(serializers.ModelSerializer):
    history = KYCVerificationHistorySerializer(many=True, read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.username', read_only=True)
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    class Meta:
        model = KYCRecord
        fields = '__all__'
        read_only_fields = ['verified_by', 'verified_at']

class CustomerSerializer(serializers.ModelSerializer):
    risk_profile = RiskProfileSerializer(read_only=True)
    kyc_record = KYCRecordSerializer(read_only=True)
    beneficial_owners = BeneficialOwnerSerializer(many=True, read_only=True)
    documents = CustomerDocumentSerializer(many=True, read_only=True)
    display_name = serializers.CharField(read_only=True)

    class Meta:
        model = Customer
        fields = '__all__'

class CustomerCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'

    def create(self, validated_data):
        customer = super().create(validated_data)
        RiskProfile.objects.create(customer=customer)
        KYCRecord.objects.create(customer=customer)
        return customer
