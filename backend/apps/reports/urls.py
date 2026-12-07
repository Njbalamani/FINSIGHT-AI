from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ComplianceReportViewSet
router = DefaultRouter()
router.register('reports', ComplianceReportViewSet)
urlpatterns = [path('', include(router.urls))]
