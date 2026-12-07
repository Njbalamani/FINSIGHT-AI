from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import InvestigationCaseViewSet, EvidenceDocumentViewSet

router = DefaultRouter()
router.register('cases', InvestigationCaseViewSet)
router.register('evidence', EvidenceDocumentViewSet)

urlpatterns = [path('', include(router.urls))]
