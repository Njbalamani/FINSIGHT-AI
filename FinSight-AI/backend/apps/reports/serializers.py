from rest_framework import serializers
from .models import ComplianceReport

class ComplianceReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(source='generated_by.username', read_only=True)
    class Meta:
        model = ComplianceReport
        fields = '__all__'
        read_only_fields = ['generated_by','file','summary']
