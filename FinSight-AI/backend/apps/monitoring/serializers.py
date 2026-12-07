from rest_framework import serializers
from .models import MonitoringRule, MonitoringResult, AMLAlert, RiskAssessment, WatchlistEntry

class MonitoringRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitoringRule
        fields = '__all__'

class MonitoringResultSerializer(serializers.ModelSerializer):
    rule_name = serializers.CharField(source='rule.name', read_only=True)
    transaction_id_str = serializers.CharField(source='transaction.transaction_id', read_only=True)
    class Meta:
        model = MonitoringResult
        fields = '__all__'

class AMLAlertSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    transaction_id_str = serializers.CharField(source='transaction.transaction_id', read_only=True)
    rule_name = serializers.CharField(source='rule.name', read_only=True)
    class Meta:
        model = AMLAlert
        fields = '__all__'

class RiskAssessmentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    assessed_by_name = serializers.CharField(source='assessed_by.username', read_only=True)
    class Meta:
        model = RiskAssessment
        fields = '__all__'

class WatchlistEntrySerializer(serializers.ModelSerializer):
    added_by_name = serializers.CharField(source='added_by.username', read_only=True)
    class Meta:
        model = WatchlistEntry
        fields = '__all__'
        read_only_fields = ['added_by']
