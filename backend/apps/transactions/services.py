from datetime import timedelta
from django.db.models import Avg, Sum, Count, Q
from django.utils import timezone
from .models import Transaction, TransactionFeature

HIGH_RISK_COUNTRIES = {'IR','KP','SY','AF','MM'}  # demo placeholder list for synthetic/testing rules only

def compute_features(txn: Transaction):
    sender = txn.sender
    now = txn.timestamp
    last_24h = now - timedelta(hours=24)
    last_30d = now - timedelta(days=30)

    sender_txns_24h = Transaction.objects.filter(sender=sender, timestamp__gte=last_24h, timestamp__lte=now).exclude(id=txn.id) if sender else Transaction.objects.none()
    sender_txns_30d = Transaction.objects.filter(sender=sender, timestamp__gte=last_30d, timestamp__lte=now).exclude(id=txn.id) if sender else Transaction.objects.none()
    sender_count_24h = sender_txns_24h.count()
    sender_total_24h = float(sender_txns_24h.aggregate(s=Sum('amount'))['s'] or 0)
    sender_avg_30d = float(sender_txns_30d.aggregate(a=Avg('amount'))['a'] or 0)
    amount = float(txn.amount)
    ratio = (amount / sender_avg_30d) if sender_avg_30d > 0 else (1.0 if amount > 0 else 0.0)
    receiver_count_24h = 0
    if txn.receiver:
        receiver_count_24h = Transaction.objects.filter(receiver=txn.receiver, timestamp__gte=last_24h, timestamp__lte=now).exclude(id=txn.id).count()
    is_cross_border = bool(txn.country_origin and txn.country_destination and txn.country_origin != txn.country_destination)
    is_high_risk_country = (txn.country_destination in HIGH_RISK_COUNTRIES) or (txn.country_origin in HIGH_RISK_COUNTRIES)
    is_round = amount >= 1000 and amount % 1000 == 0
    # velocity: simple normalized score
    velocity = min(1.0, (sender_count_24h / 10.0) + (sender_total_24h / 50000.0))

    feature_data = {
        'transaction': txn,
        'sender_txn_count_24h': sender_count_24h,
        'sender_total_24h': sender_total_24h,
        'sender_avg_amount_30d': sender_avg_30d,
        'amount_to_avg_ratio': ratio,
        'is_cross_border': is_cross_border,
        'is_high_risk_country': is_high_risk_country,
        'receiver_txn_count_24h': receiver_count_24h,
        'hour_of_day': now.hour,
        'day_of_week': now.weekday(),
        'is_round_amount': is_round,
        'velocity_score': round(velocity, 4),
    }
    obj, _ = TransactionFeature.objects.update_or_create(transaction=txn, defaults={k:v for k,v in feature_data.items() if k!='transaction'})
    return {
        'sender_txn_count_24h': sender_count_24h,
        'sender_total_24h': sender_total_24h,
        'sender_avg_amount_30d': sender_avg_30d,
        'amount_to_avg_ratio': ratio,
        'is_cross_border': is_cross_border,
        'is_high_risk_country': is_high_risk_country,
        'receiver_txn_count_24h': receiver_count_24h,
        'hour_of_day': now.hour,
        'day_of_week': now.weekday(),
        'is_round_amount': is_round,
        'velocity_score': round(velocity, 4),
        'amount': amount,
    }
