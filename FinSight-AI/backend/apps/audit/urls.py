from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, SecurityEventViewSet

router = DefaultRouter()
router.register('logs', AuditLogViewSet)
router.register('security-events', SecurityEventViewSet)

urlpatterns = [path('', include(router.urls))]
