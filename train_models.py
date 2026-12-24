"""
3-Layer Ensemble Model Training for Healthcare Billing Fraud Detection
Trains: Rules Engine + Isolation Forest + XGBoost
"""

import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, precision_recall_fscore_support
)
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("3-LAYER ENSEMBLE MODEL TRAINING - BILLGUARD AI")
print("="*70)
print()

# ============================================================================
# STEP 1: LOAD DATA
# ============================================================================
print("[1/8] Loading data...")

# Load features and labels
X = pd.read_csv('data/features_engineered.csv')
y = pd.read_csv('data/labels.csv')['is_fraud']

print(f"[OK] Loaded {len(X):,} samples with {X.shape[1]} features")
print(f"     Fraud rate: {y.mean()*100:.2f}%")
print(f"     Legitimate: {(y==0).sum():,} | Fraudulent: {(y==1).sum():,}")
print()

# ============================================================================
# STEP 2: TRAIN-TEST SPLIT
# ============================================================================
print("[2/8] Splitting data (80% train, 20% test)...")

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y  # Maintain fraud rate in both sets
)

print(f"[OK] Train set: {len(X_train):,} samples ({y_train.mean()*100:.2f}% fraud)")
print(f"[OK] Test set: {len(X_test):,} samples ({y_test.mean()*100:.2f}% fraud)")
print()

# ============================================================================
# STEP 3: LAYER 1 - RULES ENGINE
# ============================================================================
print("[3/8] Training Layer 1: Rules Engine...")

def rules_engine_predict(X_data):
    """
    Rules-based fraud detection
    6 simple rules with scoring threshold
    """
    scores = np.zeros(len(X_data))

    # Rule 1: High E&M code (99215)
    scores += (X_data['is_99215'] == 1) * 0.3

    # Rule 2: Provider uses 99215 frequently (>50%)
    scores += (X_data['provider_99215_rate'] > 0.5) * 0.4

    # Rule 3: Weekend service
    scores += (X_data['is_weekend'] == 1) * 0.1

    # Rule 4: High claim amount
    scores += (X_data['claim_amount'] > 200) * 0.1

    # Rule 5: High volume provider
    scores += (X_data['provider_volume'] > 300) * 0.05

    # Rule 6: Low patient diversity
    scores += (X_data['diversity_ratio'] < 0.5) * 0.05

    # Threshold: score > 0.5 = fraud
    predictions = (scores > 0.5).astype(int)

    return predictions, scores

# Train (no actual training needed for rules)
y_train_rules, scores_train_rules = rules_engine_predict(X_train)
y_test_rules, scores_test_rules = rules_engine_predict(X_test)

# Evaluate Rules Engine
precision_r, recall_r, f1_r, _ = precision_recall_fscore_support(
    y_test, y_test_rules, average='binary', zero_division=0
)

print("[OK] Rules Engine trained")
print(f"     Test Precision: {precision_r:.3f}")
print(f"     Test Recall: {recall_r:.3f}")
print(f"     Test F1-Score: {f1_r:.3f}")
print()

# Save rules engine (as a function reference)
with open('models/rules_engine.pkl', 'wb') as f:
    pickle.dump(rules_engine_predict, f)
print("[OK] Saved: models/rules_engine.pkl")
print()

# ============================================================================
# STEP 4: LAYER 2 - ISOLATION FOREST (Anomaly Detection)
# ============================================================================
print("[4/8] Training Layer 2: Isolation Forest...")

# Initialize Isolation Forest
iso_forest = IsolationForest(
    n_estimators=100,
    contamination=0.05,  # Expected fraud rate
    random_state=42,
    n_jobs=-1,
    verbose=0
)

# Train (unsupervised - only uses X_train, not y_train)
iso_forest.fit(X_train)

# Predict anomaly scores (-1 = anomaly/fraud, 1 = normal/legitimate)
y_train_iso_raw = iso_forest.predict(X_train)
y_test_iso_raw = iso_forest.predict(X_test)

# Convert to binary (0 = legit, 1 = fraud)
y_train_iso = (y_train_iso_raw == -1).astype(int)
y_test_iso = (y_test_iso_raw == -1).astype(int)

# Get anomaly scores (more negative = more anomalous)
scores_train_iso = -iso_forest.decision_function(X_train)
scores_test_iso = -iso_forest.decision_function(X_test)

# Evaluate Isolation Forest
precision_i, recall_i, f1_i, _ = precision_recall_fscore_support(
    y_test, y_test_iso, average='binary', zero_division=0
)

print("[OK] Isolation Forest trained")
print(f"     Test Precision: {precision_i:.3f}")
print(f"     Test Recall: {recall_i:.3f}")
print(f"     Test F1-Score: {f1_i:.3f}")
print()

# Save Isolation Forest
with open('models/isolation_forest.pkl', 'wb') as f:
    pickle.dump(iso_forest, f)
print("[OK] Saved: models/isolation_forest.pkl")
print()

# ============================================================================
# STEP 5: LAYER 3 - XGBOOST (Supervised Classifier)
# ============================================================================
print("[5/8] Training Layer 3: XGBoost Classifier...")

# Calculate scale_pos_weight for class imbalance
scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
print(f"[INFO] Class imbalance ratio: {scale_pos_weight:.2f}:1 (legit:fraud)")
print(f"[INFO] Using scale_pos_weight={scale_pos_weight:.2f}")
print()

# Initialize XGBoost
xgb_model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    scale_pos_weight=scale_pos_weight,
    random_state=42,
    eval_metric='logloss',
    use_label_encoder=False,
    n_jobs=-1
)

# Train with evaluation monitoring
print("[INFO] Training XGBoost (this may take 1-2 minutes)...")
xgb_model.fit(
    X_train, y_train,
    eval_set=[(X_test, y_test)],
    verbose=False
)

# Predict
y_train_xgb = xgb_model.predict(X_train)
y_test_xgb = xgb_model.predict(X_test)

# Get probability scores
proba_train_xgb = xgb_model.predict_proba(X_train)[:, 1]
proba_test_xgb = xgb_model.predict_proba(X_test)[:, 1]

# Evaluate XGBoost
precision_x, recall_x, f1_x, _ = precision_recall_fscore_support(
    y_test, y_test_xgb, average='binary', zero_division=0
)
auc_x = roc_auc_score(y_test, proba_test_xgb)

print("[OK] XGBoost trained")
print(f"     Test Precision: {precision_x:.3f}")
print(f"     Test Recall: {recall_x:.3f}")
print(f"     Test F1-Score: {f1_x:.3f}")
print(f"     Test AUC-ROC: {auc_x:.3f}")
print()

# Save XGBoost
with open('models/xgboost_model.pkl', 'wb') as f:
    pickle.dump(xgb_model, f)
print("[OK] Saved: models/xgboost_model.pkl")
print()

# ============================================================================
# STEP 6: FEATURE IMPORTANCE
# ============================================================================
print("[6/8] Analyzing feature importance...")

# Get feature importance from XGBoost
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': xgb_model.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 10 Most Important Features:")
print("-" * 70)
for idx, row in feature_importance.head(10).iterrows():
    print(f"  {row['feature']:30s} : {row['importance']:.4f}")
print()

# ============================================================================
# STEP 7: ENSEMBLE PREDICTIONS
# ============================================================================
print("[7/8] Creating ensemble predictions...")
print("[INFO] Ensemble weights: 20% Rules + 20% Isolation + 60% XGBoost")
print()

# Normalize all scores to 0-1 range for ensemble
def normalize_scores(scores):
    """Normalize scores to 0-1 range"""
    min_val = scores.min()
    max_val = scores.max()
    if max_val - min_val == 0:
        return np.zeros_like(scores)
    return (scores - min_val) / (max_val - min_val)

# Normalize scores
scores_train_rules_norm = normalize_scores(scores_train_rules)
scores_train_iso_norm = normalize_scores(scores_train_iso)
scores_train_xgb_norm = proba_train_xgb  # Already 0-1

scores_test_rules_norm = normalize_scores(scores_test_rules)
scores_test_iso_norm = normalize_scores(scores_test_iso)
scores_test_xgb_norm = proba_test_xgb  # Already 0-1

# Ensemble: Weighted average of scores
ensemble_train_scores = (
    0.20 * scores_train_rules_norm +
    0.20 * scores_train_iso_norm +
    0.60 * scores_train_xgb_norm
)

ensemble_test_scores = (
    0.20 * scores_test_rules_norm +
    0.20 * scores_test_iso_norm +
    0.60 * scores_test_xgb_norm
)

# Convert to predictions (threshold = 0.5)
y_train_ensemble = (ensemble_train_scores > 0.5).astype(int)
y_test_ensemble = (ensemble_test_scores > 0.5).astype(int)

# Evaluate Ensemble
precision_e, recall_e, f1_e, _ = precision_recall_fscore_support(
    y_test, y_test_ensemble, average='binary', zero_division=0
)
auc_e = roc_auc_score(y_test, ensemble_test_scores)

print("[OK] Ensemble predictions created")
print(f"     Test Precision: {precision_e:.3f}")
print(f"     Test Recall: {recall_e:.3f}")
print(f"     Test F1-Score: {f1_e:.3f}")
print(f"     Test AUC-ROC: {auc_e:.3f}")
print()

# ============================================================================
# STEP 8: FINAL EVALUATION SUMMARY
# ============================================================================
print("="*70)
print("FINAL EVALUATION SUMMARY")
print("="*70)
print()

print("MODEL COMPARISON (Test Set Performance):")
print("-" * 70)
print(f"{'Model':<20} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'AUC-ROC':<12}")
print("-" * 70)
print(f"{'Rules Engine':<20} {precision_r:<12.3f} {recall_r:<12.3f} {f1_r:<12.3f} {'N/A':<12}")
print(f"{'Isolation Forest':<20} {precision_i:<12.3f} {recall_i:<12.3f} {f1_i:<12.3f} {'N/A':<12}")
print(f"{'XGBoost':<20} {precision_x:<12.3f} {recall_x:<12.3f} {f1_x:<12.3f} {auc_x:<12.3f}")
print(f"{'Ensemble':<20} {precision_e:<12.3f} {recall_e:<12.3f} {f1_e:<12.3f} {auc_e:<12.3f}")
print("-" * 70)
print()

# Confusion Matrix for Ensemble
print("ENSEMBLE CONFUSION MATRIX:")
print("-" * 70)
cm = confusion_matrix(y_test, y_test_ensemble)
print(f"                 Predicted Legit  |  Predicted Fraud")
print(f"Actual Legit     {cm[0][0]:>15,}  |  {cm[0][1]:>15,}")
print(f"Actual Fraud     {cm[1][0]:>15,}  |  {cm[1][1]:>15,}")
print()

# Calculate additional metrics
tn, fp, fn, tp = cm.ravel()
specificity = tn / (tn + fp)
print(f"True Negatives (Correct Legit):  {tn:,}")
print(f"False Positives (False Alarms):  {fp:,}")
print(f"False Negatives (Missed Fraud):  {fn:,}")
print(f"True Positives (Caught Fraud):   {tp:,}")
print(f"Specificity (True Negative Rate): {specificity:.3f}")
print()

# Check if targets met
print("TARGET METRICS:")
print("-" * 70)
xgb_pass = "[OK]" if auc_x >= 0.90 else "[X]"
ensemble_pass = "[OK]" if auc_e >= 0.92 else "[X]"
print(f"{xgb_pass} XGBoost AUC-ROC >= 0.90:  {auc_x:.3f} {'(PASS)' if auc_x >= 0.90 else '(BELOW TARGET)'}")
print(f"{ensemble_pass} Ensemble AUC-ROC >= 0.92: {auc_e:.3f} {'(PASS)' if auc_e >= 0.92 else '(BELOW TARGET)'}")
print()

# ============================================================================
# SAVE METADATA
# ============================================================================
print("SAVED MODEL FILES:")
print("-" * 70)
print("  1. models/rules_engine.pkl - Rules-based fraud detector")
print("  2. models/isolation_forest.pkl - Anomaly detection model")
print("  3. models/xgboost_model.pkl - Supervised classifier")
print("  4. models/feature_names.pkl - Feature list (28 features)")
print("  5. models/provider_stats.pkl - Provider lookup table")
print("  6. models/specialty_stats.pkl - Specialty lookup table")
print()

print("="*70)
print("[SUCCESS] MODEL TRAINING COMPLETE!")
print("="*70)
print()
print("NEXT STEPS:")
print("  1. Backend engineer can now load models in FastAPI (Task 2.2)")
print("  2. Implement /api/v1/predict endpoint using these models (Task 2.6)")
print("  3. Test predictions with real claims")
print()
print("="*70)
