from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, CustomerDocumentViewSet, KYCRecordViewSet, BeneficialOwnerViewSet, RiskProfileViewSet

router = DefaultRouter()
router.register('customers', CustomerViewSet)
router.register('documents', CustomerDocumentViewSet)
router.register('kyc', KYCRecordViewSet)
router.register('beneficial-owners', BeneficialOwnerViewSet)
router.register('risk-profiles', RiskProfileViewSet)

urlpatterns = [path('', include(router.urls))]
