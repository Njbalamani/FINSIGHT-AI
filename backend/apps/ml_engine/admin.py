from django.contrib import admin
from .models import AIModel, ModelVersion, ModelPrediction
admin.site.register([AIModel, ModelVersion, ModelPrediction])
