from django.db import models
from apps.core.models import TimeStampedModel
from apps.transactions.models import Transaction
from apps.customers.models import Customer

class AIModel(TimeStampedModel):
    MODEL_TYPES = [('ISOLATION_FOREST','Isolation Forest'),('LOF','Local Outlier Factor'),('RANDOM_FOREST','Random Forest'),('XGBOOST','XGBoost')]
    name = models.CharField(max_length=100)
    model_type = models.CharField(max_length=50, choices=MODEL_TYPES)
    description = models.TextField(blank=True)
    feature_schema = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.model_type})"

class ModelVersion(TimeStampedModel):
    model = models.ForeignKey(AIModel, on_delete=models.CASCADE, related_name='versions')
    version = models.CharField(max_length=50)
    artifact_path = models.CharField(max_length=500, blank=True)
    metrics = models.JSONField(default=dict, blank=True)
    training_data_label = models.CharField(max_length=100, default='SYNTHETIC_DEMO_DATA')
    trained_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('model', 'version')
        ordering = ['-trained_at']

class ModelPrediction(TimeStampedModel):
    model_version = models.ForeignKey(ModelVersion, on_delete=models.CASCADE, related_name='predictions')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='ml_predictions')
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL, related_name='ml_predictions')
    anomaly_score = models.FloatField()
    is_anomaly = models.BooleanField(default=False)
    risk_category = models.CharField(max_length=20, default='LOW')
    explanation = models.JSONField(default=dict, blank=True)
    confidence = models.FloatField(null=True, blank=True)
    predicted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-predicted_at']
