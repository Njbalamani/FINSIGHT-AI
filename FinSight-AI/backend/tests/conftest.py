import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from apps.accounts.models import Role
from apps.customers.models import Customer, KYCRecord, RiskProfile
from apps.transactions.models import BankAccount, Transaction
from apps.monitoring.models import MonitoringRule
from apps.monitoring.services import seed_default_rules

@pytest.fixture
def api():
    return APIClient()

@pytest.fixture
def roles(db):
    out = {}
    for name,_ in Role.NAME_CHOICES:
        out[name], _ = Role.objects.get_or_create(name=name)
    return out

@pytest.fixture
def admin_user(db, roles):
    U = get_user_model()
    u = U.objects.create_user(username='admin1', password='Password123!', role=roles['SUPER_ADMIN'], email='a@a.test')
    return u

@pytest.fixture
def auth_api(api, admin_user):
    res = api.post('/api/auth/login/', {'username':'admin1','password':'Password123!'}, format='json')
    assert res.status_code == 200
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
    return api

@pytest.fixture
def customer(db):
    c = Customer.objects.create(customer_id='CUST-T1', customer_type='INDIVIDUAL', first_name='Test', last_name='User', country='US')
    KYCRecord.objects.create(customer=c, status='VERIFIED')
    RiskProfile.objects.create(customer=c)
    return c

@pytest.fixture
def account(customer):
    return BankAccount.objects.create(account_number='ACCT-T-1', customer=customer, currency='USD', country='US')
