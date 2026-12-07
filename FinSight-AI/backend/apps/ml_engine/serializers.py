from rest_framework import serializers
from .models import AIModel, ModelVersion, ModelPrediction

class AIModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIModel
        fields = '__all__'

class ModelVersionSerializer(serializers.ModelSerializer):
    model_name = serializers.CharField(source='model.name', read_only=True)
    model_type = serializers.CharField(source='model.model_type', read_only=True)
    class Meta:
        model = ModelVersion
        fields = '__all__'

class ModelPredictionSerializer(serializers.ModelSerializer):
    model_name = serializers.CharField(source='model_version.model.name', read_only=True)
    model_version_str = serializers.CharField(source='model_version.version', read_only=True)
    transaction_id_str = serializers.CharField(source='transaction.transaction_id', read_only=True)
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    class Meta:
        model = ModelPrediction
        fields = '__all__'
