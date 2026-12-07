from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from .models import MonitoringRule, MonitoringResult, AMLAlert, RiskAssessment, WatchlistEntry
from apps.audit.models import AuditLog

DEFAULT_RULES = [
    {'rule_id':'R001','name':'Unusually Large Transaction','rule_type':'LARGE_AMOUNT','severity':'HIGH','description':'Flags transactions above configured amount threshold.','threshold':{'amount':10000}},
    {'rule_id':'R002','name':'Rapid Repeated Transactions','rule_type':'RAPID_REPEAT','severity':'HIGH','description':'Flags many transactions by same sender in a short window.','threshold':{'count':5,'window_hours':24}},
    {'rule_id':'R003','name':'Structuring / Smurfing','rule_type':'STRUCTURING','severity':'CRITICAL','description':'Flags multiple near-threshold cash-like transactions in a window.','threshold':{'min_amount':2000,'max_amount':9999,'count':3,'window_hours':48}},
    {'rule_id':'R004','name':'Unusual Frequency','rule_type':'HIGH_FREQUENCY','severity':'MEDIUM','description':'Flags high transaction frequency compared to normal.','threshold':{'count':8,'window_hours':24}},
    {'rule_id':'R005','name':'Circular Transaction Pattern','rule_type':'CIRCULAR','severity':'CRITICAL','description':'Flags simple circular flow A->B and B->A in lookback window.','threshold':{'window_days':7}},
    {'rule_id':'R006','name':'Dormant Account Activity','rule_type':'DORMANT_ACTIVITY','severity':'HIGH','description':'Flags activity from an account marked dormant.','threshold':{}},
    {'rule_id':'R007','name':'Unusual Cross-Border Activity','rule_type':'CROSS_BORDER','severity':'HIGH','description':'Flags cross-border transfers above threshold or to high-risk destinations.','threshold':{'amount':3000}},
    {'rule_id':'R008','name':'Sudden Behavior Change','rule_type':'BEHAVIOR_CHANGE','severity':'MEDIUM','description':'Flags amount significantly above sender 30-day average.','threshold':{'ratio':5}},
    {'rule_id':'R009','name':'High-Risk Counterparty','rule_type':'HIGH_RISK_COUNTERPARTY','severity':'HIGH','description':'Flags transactions involving PEP/sanctions-review/high-risk counterparties.','threshold':{}},
    {'rule_id':'R010','name':'Unusual Account-to-Account Transfer','rule_type':'UNUSUAL_ACCOUNT_TRANSFER','severity':'MEDIUM','description':'Flags unusually large or round-number account transfers.','threshold':{'amount':5000}},
    {'rule_id':'R011','name':'Watchlist Match','rule_type':'WATCHLIST_MATCH','severity':'HIGH','description':'Flags transactions involving watchlisted entities/countries/accounts (internal demo watchlist).','threshold':{}},
]


def seed_default_rules():
    for r in DEFAULT_RULES:
        MonitoringRule.objects.get_or_create(rule_id=r['rule_id'], defaults=r)


def _create_alert(txn, rule, explanation, score, source='RULE'):
    from uuid import uuid4
    from apps.core.models import Notification
    alert = AMLAlert.objects.create(
        alert_id=f"AL-{uuid4().hex[:10].upper()}",
        transaction=txn,
        customer=txn.sender or txn.receiver,
        rule=rule,
        source=source,
        severity=rule.severity if rule else 'MEDIUM',
        status='NEW',
        title=(rule.name if rule else 'ML Anomaly Detected'),
        description=explanation,
        risk_score=score,
    )
    if alert.severity in ['HIGH','CRITICAL']:
        Notification.objects.create(
            title=f"{alert.severity} AML Alert: {alert.alert_id}",
            message=alert.description[:300],
            severity='CRITICAL' if alert.severity=='CRITICAL' else 'WARNING',
            link='/monitoring',
            metadata={'alert_id': alert.alert_id, 'transaction_id': getattr(txn,'transaction_id',None)}
        )
    return alert


def evaluate_transaction_rules(txn, features):
    seed_default_rules()
    triggered = []
    results = []
    for rule in MonitoringRule.objects.filter(is_enabled=True):
        is_triggered, explanation, details, score = _eval_rule(rule, txn, features)
        mr = MonitoringResult.objects.create(
            rule=rule, transaction=txn, triggered=is_triggered, severity=rule.severity,
            explanation=explanation, details=details
        )
        results.append({'rule': rule.rule_id, 'name': rule.name, 'triggered': is_triggered, 'severity': rule.severity, 'explanation': explanation})
        if is_triggered:
            triggered.append({'rule': rule, 'explanation': explanation, 'score': score})
            # create alert if no open alert for same txn+rule
            exists = AMLAlert.objects.filter(transaction=txn, rule=rule).exclude(status__in=['CLOSED','FALSE_POSITIVE']).exists()
            if not exists:
                alert = _create_alert(txn, rule, explanation, score)
                # auto-create case for HIGH/CRITICAL
                if rule.severity in ['HIGH','CRITICAL']:
                    _ensure_case_for_alert(alert)
    return {'triggered_count': len(triggered), 'results': results}


def _ensure_case_for_alert(alert):
    from uuid import uuid4
    from apps.cases.models import InvestigationCase
    if alert.cases.exists():
        return alert.cases.first()
    case = InvestigationCase.objects.create(
        case_id=f"CASE-{uuid4().hex[:10].upper()}",
        title=f"Investigation: {alert.title}",
        description=alert.description,
        status='NEW',
        priority='HIGH' if alert.severity in ['HIGH','CRITICAL'] else 'MEDIUM',
        customer=alert.customer,
        alert=alert,
    )
    if alert.transaction:
        case.case_transactions.create(transaction=alert.transaction, note='Triggering transaction')
    return case


def _eval_rule(rule, txn, f):
    t = rule.threshold or {}
    amt = float(txn.amount)
    sender = txn.sender
    now = txn.timestamp
    if rule.rule_type == 'LARGE_AMOUNT':
        thr = float(t.get('amount', 10000))
        ok = amt >= thr
        return ok, f"Amount {amt:.2f} >= threshold {thr:.2f}" if ok else f"Amount {amt:.2f} below threshold {thr:.2f}", {'amount': amt, 'threshold': thr}, 70 if ok else 0

    if rule.rule_type == 'RAPID_REPEAT':
        window = int(t.get('window_hours', 24)); cnt_thr = int(t.get('count', 5))
        cnt = f.get('sender_txn_count_24h', 0) + 1
        ok = sender and cnt >= cnt_thr
        return ok, f"{cnt} sender transactions within {window}h (threshold {cnt_thr})" if ok else f"{cnt} sender transactions within {window}h", {'count': cnt, 'threshold': cnt_thr}, 65 if ok else 0

    if rule.rule_type == 'STRUCTURING':
        min_a = float(t.get('min_amount', 2000)); max_a = float(t.get('max_amount', 9999)); cnt_thr=int(t.get('count',3)); hrs=int(t.get('window_hours',48))
        if not sender:
            return False, 'No sender for structuring check', {}, 0
        window_start = now - timedelta(hours=hrs)
        qs = sender.sent_transactions.filter(timestamp__gte=window_start, timestamp__lte=now, amount__gte=min_a, amount__lte=max_a)
        cnt = qs.count()
        ok = cnt >= cnt_thr
        return ok, f"{cnt} transactions between {min_a}-{max_a} in {hrs}h (threshold {cnt_thr})" if ok else f"{cnt} near-threshold txns in {hrs}h", {'count': cnt, 'threshold': cnt_thr}, 85 if ok else 0

    if rule.rule_type == 'HIGH_FREQUENCY':
        cnt_thr = int(t.get('count', 8))
        cnt = f.get('sender_txn_count_24h', 0) + 1
        ok = sender and cnt >= cnt_thr
        return ok, f"High frequency: {cnt} txns/24h >= {cnt_thr}" if ok else f"Frequency {cnt}/24h", {'count':cnt,'threshold':cnt_thr}, 55 if ok else 0

    if rule.rule_type == 'CIRCULAR':
        days = int(t.get('window_days', 7))
        ok = False
        details = {}
        if sender and txn.receiver:
            window_start = now - timedelta(days=days)
            reverse = txn.receiver.sent_transactions.filter(receiver=sender, timestamp__gte=window_start, timestamp__lte=now).exists()
            ok = reverse
            details = {'reverse_flow_found': reverse, 'window_days': days}
        return ok, "Circular flow detected (sender and receiver exchanged funds in window)" if ok else "No circular flow detected", details, 90 if ok else 0

    if rule.rule_type == 'DORMANT_ACTIVITY':
        dormant = bool((txn.source_account and txn.source_account.is_dormant) or (txn.destination_account and txn.destination_account.is_dormant))
        return dormant, "Transaction involves dormant account" if dormant else "No dormant account involvement", {'dormant': dormant}, 75 if dormant else 0

    if rule.rule_type == 'CROSS_BORDER':
        thr = float(t.get('amount', 3000))
        ok = bool(f.get('is_cross_border')) and (amt >= thr or bool(f.get('is_high_risk_country')))
        reason = "Cross-border transaction"
        if f.get('is_high_risk_country'): reason += " involving high-risk country (demo list)"
        reason += f" amount {amt:.2f}"
        return ok, reason if ok else "No unusual cross-border activity", {'is_cross_border':f.get('is_cross_border'),'is_high_risk_country':f.get('is_high_risk_country'),'amount':amt}, 70 if ok else 0

    if rule.rule_type == 'BEHAVIOR_CHANGE':
        ratio_thr = float(t.get('ratio', 5))
        ratio = float(f.get('amount_to_avg_ratio', 0))
        ok = sender and f.get('sender_avg_amount_30d', 0) > 0 and ratio >= ratio_thr
        return ok, f"Amount is {ratio:.2f}x sender 30-day average (threshold {ratio_thr}x)" if ok else f"Amount/avg ratio {ratio:.2f}", {'ratio': ratio, 'threshold': ratio_thr}, 60 if ok else 0

    if rule.rule_type == 'HIGH_RISK_COUNTERPARTY':
        risky = False
        reasons = []
        for party, label in [(txn.sender,'sender'), (txn.receiver,'receiver')]:
            if not party: continue
            if party.is_pep:
                risky = True; reasons.append(f"{label} is PEP")
            if party.sanctions_status in ['MATCH_REVIEW','CONFIRMED_MATCH']:
                risky = True; reasons.append(f"{label} sanctions status {party.sanctions_status}")
            rp = getattr(party, 'risk_profile', None)
            if rp and rp.risk_level in ['HIGH','CRITICAL']:
                risky = True; reasons.append(f"{label} risk profile {rp.risk_level}")
        return risky, '; '.join(reasons) if reasons else 'No high-risk counterparty indicators', {'reasons': reasons}, 80 if risky else 0

    if rule.rule_type == 'UNUSUAL_ACCOUNT_TRANSFER':
        thr = float(t.get('amount', 5000))
        ok = txn.transaction_type in ['TRANSFER','INTERNATIONAL'] and (amt >= thr and (f.get('is_round_amount') or f.get('amount_to_avg_ratio',0) >= 4))
        return ok, f"Unusual account transfer: amount {amt:.2f}, round={f.get('is_round_amount')}, ratio={f.get('amount_to_avg_ratio',0):.2f}" if ok else "No unusual transfer pattern", {'amount':amt}, 55 if ok else 0

    if rule.rule_type == 'WATCHLIST_MATCH':
        matches = []
        for e in WatchlistEntry.objects.filter(is_active=True):
            v = e.value.strip().lower()
            if not v: continue
            if e.entry_type == 'COUNTRY' and (txn.country_origin.lower()==v or txn.country_destination.lower()==v):
                matches.append(f"Country {e.value}")
            if e.entry_type == 'ACCOUNT':
                if (txn.source_account and txn.source_account.account_number.lower()==v) or (txn.destination_account and txn.destination_account.account_number.lower()==v):
                    matches.append(f"Account {e.value}")
            if e.entry_type == 'CUSTOMER_ID':
                if (txn.sender and txn.sender.customer_id.lower()==v) or (txn.receiver and txn.receiver.customer_id.lower()==v):
                    matches.append(f"Customer {e.value}")
            if e.entry_type == 'NAME':
                for party in [txn.sender, txn.receiver]:
                    if party and v in party.display_name.lower():
                        matches.append(f"Name match {e.value}")
            if e.entry_type == 'KEYWORD':
                text = f"{txn.description} {txn.reference}".lower()
                if v in text:
                    matches.append(f"Keyword {e.value}")
        ok = len(matches) > 0
        return ok, ('Watchlist match: ' + '; '.join(matches)) if ok else 'No watchlist match', {'matches': matches}, 85 if ok else 0

    return False, 'Rule type not implemented', {}, 0


def update_customer_risk_profile(customer):
    from apps.transactions.models import Transaction
    from apps.customers.models import RiskProfile
    profile, _ = RiskProfile.objects.get_or_create(customer=customer)
    if profile.manual_override:
        return profile
    now = timezone.now()
    last_90 = now - timedelta(days=90)
    txns = Transaction.objects.filter(Q(sender=customer) | Q(receiver=customer))
    txn_count = txns.filter(timestamp__gte=last_90).count()
    alerts = customer.alerts.all()
    open_alerts = alerts.exclude(status__in=['CLOSED','FALSE_POSITIVE']).count()
    high_alerts = alerts.filter(severity__in=['HIGH','CRITICAL']).count()
    kyc = getattr(customer, 'kyc_record', None)
    kyc_status = kyc.status if kyc else 'PENDING'

    score = 0
    reasons = []
    if kyc_status in ['PENDING','REJECTED','EXPIRED']:
        score += 20; reasons.append(f"KYC status is {kyc_status}")
    elif kyc_status == 'VERIFIED':
        score += 0; reasons.append("KYC verified")
    if customer.is_pep:
        score += 20; reasons.append("Customer is marked as PEP (review required)")
    if customer.sanctions_status == 'MATCH_REVIEW':
        score += 20; reasons.append("Sanctions screening status: match review")
    if customer.sanctions_status == 'CONFIRMED_MATCH':
        score += 40; reasons.append("Sanctions screening status: confirmed match")
    if open_alerts > 0:
        add = min(20, open_alerts * 5)
        score += add; reasons.append(f"{open_alerts} open AML alert(s)")
    if high_alerts > 0:
        add = min(20, high_alerts * 5)
        score += add; reasons.append(f"{high_alerts} high/critical alert(s) in history")
    if txn_count > 50:
        score += 10; reasons.append(f"High activity volume: {txn_count} txns in 90 days")
    # rule violations count
    from apps.monitoring.models import MonitoringResult
    violations = MonitoringResult.objects.filter(transaction__sender=customer, triggered=True, created_at__gte=last_90).count()
    if violations > 0:
        add = min(20, violations * 2)
        score += add; reasons.append(f"{violations} triggered rule result(s) in 90 days")

    score = min(100, score)
    if score >= 75:
        level = 'CRITICAL'
    elif score >= 50:
        level = 'HIGH'
    elif score >= 25:
        level = 'MEDIUM'
    else:
        level = 'LOW'
    profile.risk_score = score
    profile.risk_level = level
    profile.reason_summary = reasons
    profile.last_assessed_at = timezone.now()
    profile.save()
    RiskAssessment.objects.create(customer=customer, risk_level=level, risk_score=score, factors=reasons, notes='Auto-calculated risk assessment')
    return profile

