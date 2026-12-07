import pytest
from django.utils import timezone
from apps.transactions.models import Transaction
from apps.monitoring.services import seed_default_rules
from apps.transactions.services import compute_features

@pytest.mark.django_db
def test_login_and_me(auth_api):
    res = auth_api.get('/api/auth/me/')
    assert res.status_code == 200
    assert res.data['username'] == 'admin1'

@pytest.mark.django_db
def test_rbac_blocks_unprivileged(api, roles):
    from django.contrib.auth import get_user_model
    U=get_user_model()
    u = U.objects.create_user(username='aud', password='Password123!', role=roles['AUDITOR'])
    res = api.post('/api/auth/login/', {'username':'aud','password':'Password123!'}, format='json')
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
    # auditor cannot create users
    r = api.post('/api/auth/users/', {'username':'x','password':'Password123!'}, format='json')
    assert r.status_code in (403,401)

@pytest.mark.django_db
def test_transaction_ingest_and_duplicate(auth_api, customer, account):
    payload = {
        'transaction_id':'TXN-1','sender':customer.id,'source_account':account.id,
        'amount':'120.50','currency':'USD','timestamp':timezone.now().isoformat(),
        'transaction_type':'TRANSFER','channel':'ONLINE','status':'COMPLETED'
    }
    r1 = auth_api.post('/api/transactions/transactions/', payload, format='json')
    assert r1.status_code == 201
    r2 = auth_api.post('/api/transactions/transactions/', payload, format='json')
    assert r2.status_code == 400  # unique constraint

@pytest.mark.django_db
def test_large_amount_rule_triggers(auth_api, customer, account):
    seed_default_rules()
    payload = {
        'transaction_id':'TXN-LARGE','sender':customer.id,'source_account':account.id,
        'amount':'15000.00','currency':'USD','timestamp':timezone.now().isoformat(),
        'transaction_type':'TRANSFER','channel':'ONLINE','status':'COMPLETED'
    }
    r = auth_api.post('/api/transactions/transactions/', payload, format='json')
    assert r.status_code == 201
    txn = Transaction.objects.get(transaction_id='TXN-LARGE')
    assert txn.is_monitored is True
    assert txn.monitoring_results.filter(triggered=True).exists()

@pytest.mark.django_db
def test_dashboard_stats(auth_api):
    r = auth_api.get('/api/core/dashboard/')
    assert r.status_code == 200
    assert 'totals' in r.data
    assert 'kyc_status' in r.data
