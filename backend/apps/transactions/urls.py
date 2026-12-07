from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BankAccountViewSet, TransactionViewSet, graph_view

router = DefaultRouter()
router.register('accounts', BankAccountViewSet)
router.register('transactions', TransactionViewSet)

urlpatterns = [
    path('graph/', graph_view),
    path('', include(router.urls)),
]
