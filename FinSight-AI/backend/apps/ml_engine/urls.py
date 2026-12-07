from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AIModelViewSet, ModelVersionViewSet, ModelPredictionViewSet

router = DefaultRouter()
router.register('models', AIModelViewSet)
router.register('versions', ModelVersionViewSet)
router.register('predictions', ModelPredictionViewSet)

urlpatterns = [path('', include(router.urls))]
