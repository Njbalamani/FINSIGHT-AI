import os
from pathlib import Path
from django.conf import settings
from django.utils import timezone
import numpy as np
import pandas as pd
from joblib import dump, load
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.neighbors import LocalOutlierFactor
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from .models import AIModel, ModelVersion, ModelPrediction

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except Exception:
    HAS_XGB = False

try:
    import shap
    HAS_SHAP = True
except Exception:
    HAS_SHAP = False

FEATURE_COLS = [
    'amount','sender_txn_count_24h','sender_total_24h','sender_avg_amount_30d','amount_to_avg_ratio',
    'is_cross_border','is_high_risk_country','receiver_txn_count_24h','hour_of_day','day_of_week','is_round_amount','velocity_score'
]
ARTIFACT_DIR = Path(settings.BASE_DIR) / 'ml_artifacts'
ARTIFACT_DIR.mkdir(exist_ok=True)


def _feature_vector(features: dict):
    return [float(features.get('amount',0)),
            float(features.get('sender_txn_count_24h',0)),
            float(features.get('sender_total_24h',0)),
            float(features.get('sender_avg_amount_30d',0)),
            float(features.get('amount_to_avg_ratio',0)),
            1.0 if features.get('is_cross_border') else 0.0,
            1.0 if features.get('is_high_risk_country') else 0.0,
            float(features.get('receiver_txn_count_24h',0)),
            float(features.get('hour_of_day',0)),
            float(features.get('day_of_week',0)),
            1.0 if features.get('is_round_amount') else 0.0,
            float(features.get('velocity_score',0))]


def _synthetic_dataset(n=1500, seed=42):
    rng = np.random.default_rng(seed)
    amount = rng.lognormal(mean=7.5, sigma=0.8, size=n)  # around a few thousand
    sender_txn_count_24h = rng.poisson(2, size=n)
    sender_total_24h = amount * rng.uniform(0.2, 3.0, size=n) + rng.normal(0, 200, size=n)
    sender_avg_amount_30d = rng.lognormal(mean=7.2, sigma=0.7, size=n)
    amount_to_avg_ratio = amount / np.maximum(sender_avg_amount_30d, 1)
    is_cross_border = rng.binomial(1, 0.12, size=n)
    is_high_risk_country = rng.binomial(1, 0.04, size=n) * is_cross_border
    receiver_txn_count_24h = rng.poisson(1.5, size=n)
    hour_of_day = rng.integers(0, 24, size=n)
    day_of_week = rng.integers(0, 7, size=n)
    is_round_amount = (rng.binomial(1, 0.2, size=n))
    velocity_score = np.clip(sender_txn_count_24h/10 + sender_total_24h/50000 + rng.normal(0,0.05,n), 0, 1)

    df = pd.DataFrame({
        'amount': amount,
        'sender_txn_count_24h': sender_txn_count_24h,
        'sender_total_24h': sender_total_24h,
        'sender_avg_amount_30d': sender_avg_amount_30d,
        'amount_to_avg_ratio': amount_to_avg_ratio,
        'is_cross_border': is_cross_border,
        'is_high_risk_country': is_high_risk_country,
        'receiver_txn_count_24h': receiver_txn_count_24h,
        'hour_of_day': hour_of_day,
        'day_of_week': day_of_week,
        'is_round_amount': is_round_amount,
        'velocity_score': velocity_score,
    })
    # synthetic label for "suspicious/anomalous" pattern (development only)
    score = (
        (df['amount'] > 12000).astype(int) +
        (df['amount_to_avg_ratio'] > 5).astype(int) +
        (df['sender_txn_count_24h'] > 6).astype(int) +
        (df['is_cross_border'] == 1).astype(int) +
        (df['is_high_risk_country'] == 1).astype(int) +
        ((df['is_round_amount'] == 1) & (df['amount'] > 5000)).astype(int) +
        (df['velocity_score'] > 0.7).astype(int)
    )
    df['label'] = (score >= 3).astype(int)
    # inject a few obvious anomalies
    idx = rng.choice(n, size=max(20, n//30), replace=False)
    df.loc[idx, 'amount'] = df.loc[idx, 'amount'] * rng.uniform(4,10,size=len(idx))
    df.loc[idx, 'amount_to_avg_ratio'] = df.loc[idx, 'amount'] / np.maximum(df.loc[idx,'sender_avg_amount_30d'],1)
    df.loc[idx, 'sender_txn_count_24h'] = rng.integers(8,20,size=len(idx))
    df.loc[idx, 'velocity_score'] = np.clip(rng.uniform(0.8,1.0,size=len(idx)),0,1)
    df.loc[idx, 'label'] = 1
    return df


def train_model(model_type='ISOLATION_FOREST', name=None):
    df = _synthetic_dataset()
    X = df[FEATURE_COLS]
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    model_name = name or f"{model_type} AML Detector"
    ai_model, _ = AIModel.objects.get_or_create(name=model_name, model_type=model_type, defaults={'description':'Synthetic-trained AML anomaly model (development/demo).','feature_schema':FEATURE_COLS})

    artifact_path = ''
    metrics = {}
    version = timezone.now().strftime('v%Y%m%d%H%M%S')

    if model_type == 'ISOLATION_FOREST':
        clf = IsolationForest(n_estimators=200, contamination=0.12, random_state=42)
        clf.fit(X_train)
        # decision_function: higher = more normal; invert
        raw = -clf.decision_function(X_test)
        preds = (clf.predict(X_test) == -1).astype(int)
        # calibrate threshold via percentile for stable scoring display
        metrics = _calc_metrics(y_test, preds, raw)
        artifact_path = str(ARTIFACT_DIR / f'{ai_model.id}_{version}_iforest.joblib')
        dump({'model': clf, 'type': model_type}, artifact_path)

    elif model_type == 'LOF':
        clf = LocalOutlierFactor(n_neighbors=20, contamination=0.12, novelty=True)
        clf.fit(X_train)
        raw = -clf.decision_function(X_test)
        preds = (clf.predict(X_test) == -1).astype(int)
        metrics = _calc_metrics(y_test, preds, raw)
        artifact_path = str(ARTIFACT_DIR / f'{ai_model.id}_{version}_lof.joblib')
        dump({'model': clf, 'type': model_type}, artifact_path)

    elif model_type == 'RANDOM_FOREST':
        clf = RandomForestClassifier(n_estimators=250, max_depth=10, random_state=42, class_weight='balanced')
        clf.fit(X_train, y_train)
        prob = clf.predict_proba(X_test)[:,1]
        preds = (prob >= 0.5).astype(int)
        metrics = _calc_metrics(y_test, preds, prob)
        artifact_path = str(ARTIFACT_DIR / f'{ai_model.id}_{version}_rf.joblib')
        dump({'model': clf, 'type': model_type}, artifact_path)

    elif model_type == 'XGBOOST':
        if not HAS_XGB:
            raise ValueError('XGBoost is not installed in this environment')
        clf = XGBClassifier(n_estimators=200, max_depth=5, learning_rate=0.08, subsample=0.9, colsample_bytree=0.9,
                            eval_metric='logloss', random_state=42, scale_pos_weight=max(1.0, (len(y_train)-y_train.sum())/max(1,y_train.sum())))
        clf.fit(X_train, y_train)
        prob = clf.predict_proba(X_test)[:,1]
        preds = (prob >= 0.5).astype(int)
        metrics = _calc_metrics(y_test, preds, prob)
        artifact_path = str(ARTIFACT_DIR / f'{ai_model.id}_{version}_xgb.joblib')
        dump({'model': clf, 'type': model_type}, artifact_path)
    else:
        raise ValueError('Unsupported model type')

    # deactivate previous active versions of this model
    ModelVersion.objects.filter(model=ai_model, is_active=True).update(is_active=False)
    mv = ModelVersion.objects.create(
        model=ai_model,
        version=version,
        artifact_path=artifact_path,
        metrics=metrics,
        training_data_label='SYNTHETIC_DEMO_DATA',
        trained_at=timezone.now(),
        is_active=True,
        notes='Trained on synthetic labeled transaction features for development/demo. Metrics are measured on a synthetic holdout set.'
    )
    return mv


def _calc_metrics(y_true, y_pred, scores):
    metrics = {
        'precision': round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        'recall': round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        'f1_score': round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        'confusion_matrix': confusion_matrix(y_true, y_pred).tolist(),
        'n_samples': int(len(y_true)),
        'positive_rate_actual': round(float(np.mean(y_true)), 4),
        'positive_rate_predicted': round(float(np.mean(y_pred)), 4),
    }
    try:
        metrics['roc_auc'] = round(float(roc_auc_score(y_true, scores)), 4)
    except Exception:
        metrics['roc_auc'] = None
    return metrics


def get_active_model_version():
    mv = ModelVersion.objects.filter(is_active=True, model__is_active=True).select_related('model').order_by('-trained_at').first()
    if mv:
        return mv
    # auto-train default model if none exists (development convenience)
    try:
        return train_model('ISOLATION_FOREST')
    except Exception:
        return None


def _score_to_category(score):
    # score expected 0-100
    if score >= 80: return 'CRITICAL'
    if score >= 60: return 'HIGH'
    if score >= 35: return 'MEDIUM'
    return 'LOW'


def score_transaction(txn, features: dict):
    mv = get_active_model_version()
    if not mv or not mv.artifact_path or not os.path.exists(mv.artifact_path):
        return None
    payload = load(mv.artifact_path)
    model = payload['model']
    mtype = payload.get('type', mv.model.model_type)
    X = pd.DataFrame([_feature_vector(features)], columns=FEATURE_COLS)

    anomaly_score = 0.0
    is_anomaly = False
    confidence = None
    raw = None
    if mtype in ('ISOLATION_FOREST', 'LOF'):
        # higher means more anomalous after inversion
        decision = float(-model.decision_function(X)[0])  # higher = more anomalous
        pred = int(model.predict(X)[0] == -1)
        # map decision to 0-100-ish with sigmoid-like scaling
        anomaly_score = float(max(0, min(100, (decision + 0.2) * 100)))
        is_anomaly = bool(pred == 1 or anomaly_score >= 60)
        confidence = float(max(0.5, min(0.99, 0.5 + abs(decision))))
        raw = decision
    else:
        prob = float(model.predict_proba(X)[0][1])
        anomaly_score = float(round(prob * 100, 2))
        is_anomaly = bool(prob >= 0.5)
        confidence = float(round(max(prob, 1-prob), 4))
        raw = prob

    explanation = build_explanation(model, mtype, X, anomaly_score)
    risk_category = _score_to_category(anomaly_score)

    pred_obj = ModelPrediction.objects.create(
        model_version=mv,
        transaction=txn,
        customer=txn.sender or txn.receiver,
        anomaly_score=anomaly_score,
        is_anomaly=is_anomaly,
        risk_category=risk_category,
        explanation=explanation,
        confidence=confidence,
    )

    # Create AML alert for ML anomalies (separate from rule alerts)
    if is_anomaly:
        from apps.monitoring.models import AMLAlert
        from apps.cases.models import InvestigationCase
        from uuid import uuid4
        exists = AMLAlert.objects.filter(transaction=txn, source='ML').exclude(status__in=['CLOSED','FALSE_POSITIVE']).exists()
        if not exists:
            alert = AMLAlert.objects.create(
                alert_id=f"AL-{uuid4().hex[:10].upper()}",
                transaction=txn,
                customer=txn.sender or txn.receiver,
                rule=None,
                source='ML',
                severity='HIGH' if anomaly_score >= 70 else 'MEDIUM',
                status='NEW',
                title='ML Anomaly Detected',
                description=f"Model {mv.model.name} {mv.version} flagged transaction with anomaly score {anomaly_score:.2f}.",
                risk_score=anomaly_score,
            )
            if anomaly_score >= 70:
                case = InvestigationCase.objects.create(
                    case_id=f"CASE-{uuid4().hex[:10].upper()}",
                    title=f"ML Investigation: {txn.transaction_id}",
                    description=alert.description,
                    status='NEW', priority='HIGH', customer=alert.customer, alert=alert
                )
                case.case_transactions.create(transaction=txn, note='ML-flagged transaction')

    return {
        'model': mv.model.name,
        'model_name': mv.model.name,
        'model_version': mv.version,
        'model_type': mv.model.model_type,
        'version': mv.version,
        'anomaly_score': anomaly_score,
        'is_anomaly': is_anomaly,
        'risk_category': risk_category,
        'confidence': confidence,
        'prediction_id': pred_obj.id,
        'explanation': explanation,
        'predicted_at': pred_obj.predicted_at.isoformat(),
    }


def build_explanation(model, mtype, X, anomaly_score):
    # SHAP for supported models; otherwise fallback to simple feature contribution heuristic
    base = {'method': 'heuristic', 'top_features': []}
    try:
        if HAS_SHAP and mtype in ('RANDOM_FOREST','XGBOOST'):
            explainer = shap.TreeExplainer(model)
            sv = explainer.shap_values(X)
            # shap can return list for classifiers
            if isinstance(sv, list):
                sv = sv[1] if len(sv) > 1 else sv[0]
            vals = sv[0]
            items = []
            for name, val, xval in zip(FEATURE_COLS, vals, X.iloc[0].tolist()):
                items.append({'feature': name, 'shap_value': round(float(val), 6), 'value': round(float(xval), 6), 'direction': 'increases_risk' if val > 0 else 'decreases_risk'})
            items.sort(key=lambda x: abs(x['shap_value']), reverse=True)
            return {'method': 'shap_tree', 'top_features': items[:8], 'summary': _summary_from_features(items[:3])}
        if HAS_SHAP and mtype in ('ISOLATION_FOREST',):
            # TreeExplainer works for IsolationForest too in many shap versions; fallback if not
            explainer = shap.TreeExplainer(model)
            sv = explainer.shap_values(X)
            vals = sv[0] if hasattr(sv, '__len__') else sv
            items = []
            for name, val, xval in zip(FEATURE_COLS, vals, X.iloc[0].tolist()):
                items.append({'feature': name, 'shap_value': round(float(val), 6), 'value': round(float(xval), 6), 'direction': 'increases_anomaly' if val < 0 else 'decreases_anomaly'})
            items.sort(key=lambda x: abs(x['shap_value']), reverse=True)
            return {'method': 'shap_tree', 'top_features': items[:8], 'summary': _summary_from_features(items[:3])}
    except Exception:
        pass

    # Fallback heuristic explanation
    row = X.iloc[0].to_dict()
    weights = {
        'amount': 0.15, 'amount_to_avg_ratio': 0.2, 'sender_txn_count_24h': 0.15, 'sender_total_24h': 0.1,
        'is_cross_border': 0.08, 'is_high_risk_country': 0.12, 'is_round_amount': 0.05, 'velocity_score': 0.15
    }
    items = []
    for k, w in weights.items():
        v = float(row.get(k, 0))
        contrib = v * w
        items.append({'feature': k, 'contribution': round(contrib, 4), 'value': round(v, 4), 'direction': 'increases_risk' if contrib > 0 else 'neutral'})
    items.sort(key=lambda x: abs(x['contribution']), reverse=True)
    base['top_features'] = items[:8]
    base['summary'] = _summary_from_features(items[:3])
    base['note'] = 'SHAP explanation unavailable for this model/runtime; heuristic contribution used.'
    return base


def _summary_from_features(items):
    if not items: return 'No dominant features.'
    names = [i['feature'].replace('_',' ') for i in items]
    return 'Top contributing factors: ' + ', '.join(names) + '.'

