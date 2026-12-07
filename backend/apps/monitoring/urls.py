from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MonitoringRuleViewSet, MonitoringResultViewSet, AMLAlertViewSet, RiskAssessmentViewSet, WatchlistEntryViewSet

router = DefaultRouter()
router.register('rules', MonitoringRuleViewSet)
router.register('results', MonitoringResultViewSet)
router.register('alerts', AMLAlertViewSet)
router.register('risk-assessments', RiskAssessmentViewSet)
router.register('watchlist', WatchlistEntryViewSet)

urlpatterns = [path('', include(router.urls))]
