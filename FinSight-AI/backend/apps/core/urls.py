from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import dashboard_stats, health
from .settings_views import system_settings
from .notification_views import NotificationViewSet

router = DefaultRouter()
router.register('notifications', NotificationViewSet, basename='notifications')

urlpatterns = [
    path('health/', health),
    path('dashboard/', dashboard_stats),
    path('settings/', system_settings),
    path('', include(router.urls)),
]
