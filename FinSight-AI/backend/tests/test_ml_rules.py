import pytest
from django.utils import timezone
from apps.monitoring.services import seed_default_rules, evaluate_transaction_rules
from apps.transactions.services import compute_features
from apps.transactions.models import Transaction
from apps.ml_engine.services import train_model, score_transaction
from apps.customers.models import Customer, RiskProfile, KYCRecord

@pytest.mark.django_db
def test_rule_engine_and_risk_profile(customer, account):
    seed_default_rules()
    txn = Transaction.objects.create(
        transaction_id='TXN-R1', sender=customer, source_account=account, amount='20000', currency='USD',
        timestamp=timezone.now(), transaction_type='TRANSFER', channel='ONLINE', status='COMPLETED'
    )
    feat = compute_features(txn)
    res = evaluate_transaction_rules(txn, feat)
    assert res['triggered_count'] >= 1
    from apps.monitoring.services import update_customer_risk_profile
    p = update_customer_risk_profile(customer)
    assert p.risk_score >= 0
    assert p.risk_level in ['LOW','MEDIUM','HIGH','CRITICAL']

@pytest.mark.django_db
def test_ml_training_and_scoring(customer, account):
    mv = train_model('ISOLATION_FOREST')
    assert mv.metrics['f1_score'] >= 0
    txn = Transaction.objects.create(
        transaction_id='TXN-ML1', sender=customer, source_account=account, amount='50000', currency='USD',
        timestamp=timezone.now(), transaction_type='TRANSFER', channel='WIRE', status='COMPLETED',
        country_origin='US', country_destination='AE'
    )
    feat = compute_features(txn)
    result = score_transaction(txn, feat)
    assert result is not None
    assert 'anomaly_score' in result
    assert 'explanation' in result
    assert result['model_version']
