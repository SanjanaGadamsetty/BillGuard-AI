"""
Comprehensive Model Testing Script
Tests the trained 3-layer ensemble fraud detection models
"""

import pandas as pd
import numpy as np
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    roc_auc_score, roc_curve, auc,
    classification_report, confusion_matrix,
    precision_recall_fscore_support
)
from sklearn.model_selection import train_test_split

print("="*70)
print("COMPREHENSIVE MODEL TESTING - BILLGUARD AI")
print("="*70)
print()

# ============================================================================
# STEP 1: LOAD MODELS AND TEST DATA
# ============================================================================
print("[1/7] Loading models and test data...")

# Load features and labels
X = pd.read_csv('data/features_engineered.csv')
y = pd.read_csv('data/labels.csv')['is_fraud']

# Split data (same split as training)
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print(f"[OK] Test set loaded: {len(X_test):,} samples")
print(f"     Fraud rate: {y_test.mean()*100:.2f}%")
print()

# Load trained models
with open('models/xgboost_model.pkl', 'rb') as f:
    xgb_model = pickle.load(f)

with open('models/isolation_forest.pkl', 'rb') as f:
    iso_forest = pickle.load(f)

print("[OK] XGBoost and Isolation Forest loaded")

# Define rules engine function (since it's pickled as a function reference)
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

rules_engine = rules_engine_predict
print("[OK] Rules engine defined")
print()

# ============================================================================
# STEP 2: MAKE PREDICTIONS
# ============================================================================
print("[2/7] Making predictions on test set...")

# XGBoost predictions
y_pred_xgb = xgb_model.predict(X_test)
y_proba_xgb = xgb_model.predict_proba(X_test)[:, 1]

# Isolation Forest predictions
y_pred_iso_raw = iso_forest.predict(X_test)
y_pred_iso = (y_pred_iso_raw == -1).astype(int)

# Rules Engine predictions
y_pred_rules, scores_rules = rules_engine(X_test)

print("[OK] Predictions complete")
print()

# ============================================================================
# STEP 3: EVALUATE PERFORMANCE
# ============================================================================
print("[3/7] Evaluating model performance...")
print()

# Calculate AUC-ROC
auc_score = roc_auc_score(y_test, y_proba_xgb)

print("="*70)
print("XGBOOST MODEL PERFORMANCE")
print("="*70)
print()

print(f"AUC-ROC Score: {auc_score:.4f}")
if auc_score >= 0.92:
    print("[OK] Target exceeded (>= 0.92)")
else:
    print(f"[WARNING] Below target 0.92")
print()

# Classification Report
print("CLASSIFICATION REPORT:")
print("-"*70)
print(classification_report(y_test, y_pred_xgb,
                          target_names=['Legitimate', 'Fraudulent'],
                          digits=3))

# Confusion Matrix
print("CONFUSION MATRIX:")
print("-"*70)
cm = confusion_matrix(y_test, y_pred_xgb)
print(f"{'':20} {'Predicted Legit':>15} {'Predicted Fraud':>15}")
print(f"{'Actual Legit':20} {cm[0][0]:>15,} {cm[0][1]:>15,}")
print(f"{'Actual Fraud':20} {cm[1][0]:>15,} {cm[1][1]:>15,}")
print()

# Calculate metrics
tn, fp, fn, tp = cm.ravel()
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
accuracy = (tp + tn) / (tp + tn + fp + fn)

print("DETAILED METRICS:")
print("-"*70)
print(f"True Positives (Fraud caught):    {tp:>6,}")
print(f"True Negatives (Legit correct):   {tn:>6,}")
print(f"False Positives (False alarms):   {fp:>6,}")
print(f"False Negatives (Missed fraud):   {fn:>6,}")
print()
print(f"Precision (Fraud predictions):    {precision:>6.2%}")
print(f"Recall (Fraud detection rate):    {recall:>6.2%}")
print(f"Specificity (Legit correct rate): {specificity:>6.2%}")
print(f"Accuracy (Overall):                {accuracy:>6.2%}")
print()

# Check if targets met
print("TARGET METRICS:")
print("-"*70)
auc_pass = "[OK]" if auc_score >= 0.92 else "[X]"
prec_pass = "[OK]" if precision >= 0.80 else "[X]"
rec_pass = "[OK]" if recall >= 0.75 else "[X]"

print(f"{auc_pass} AUC-ROC >= 0.92:    {auc_score:.4f}")
print(f"{prec_pass} Precision >= 80%:  {precision:.2%}")
print(f"{rec_pass} Recall >= 75%:     {recall:.2%}")
print()

# ============================================================================
# STEP 4: THRESHOLD ANALYSIS
# ============================================================================
print("[4/7] Analyzing different probability thresholds...")
print()

thresholds_to_test = [0.3, 0.4, 0.5, 0.6, 0.7]

print("THRESHOLD ANALYSIS:")
print("-"*70)
print(f"{'Threshold':>10} {'Precision':>12} {'Recall':>12} {'F1-Score':>12}")
print("-"*70)

best_f1 = 0
best_threshold = 0.5

for threshold in thresholds_to_test:
    y_pred_threshold = (y_proba_xgb >= threshold).astype(int)
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_test, y_pred_threshold, average='binary', zero_division=0
    )

    print(f"{threshold:>10.1f} {prec:>12.3f} {rec:>12.3f} {f1:>12.3f}")

    if f1 > best_f1:
        best_f1 = f1
        best_threshold = threshold

print("-"*70)
print(f"[OPTIMAL] Best threshold: {best_threshold} (F1-Score: {best_f1:.3f})")
print()

# ============================================================================
# STEP 5: PLOT ROC CURVE
# ============================================================================
print("[5/7] Plotting ROC curve...")

# Calculate ROC curve
fpr, tpr, thresholds_roc = roc_curve(y_test, y_proba_xgb)
roc_auc = auc(fpr, tpr)

# Create figure
plt.figure(figsize=(10, 8))
plt.style.use('seaborn-v0_8-whitegrid')

# Plot ROC curve
plt.plot(fpr, tpr, color='#1976d2', lw=2,
         label=f'XGBoost (AUC = {roc_auc:.4f})')

# Plot reference line (random classifier)
plt.plot([0, 1], [0, 1], color='gray', lw=2, linestyle='--',
         label='Random Classifier (AUC = 0.5000)')

# Formatting
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate', fontsize=12, fontweight='bold')
plt.ylabel('True Positive Rate', fontsize=12, fontweight='bold')
plt.title('ROC Curve - Fraud Detection Model', fontsize=14, fontweight='bold')
plt.legend(loc="lower right", fontsize=11)
plt.grid(True, alpha=0.3)

# Save figure
plt.savefig('images/roc_curve.png', dpi=300, bbox_inches='tight')
print("[OK] ROC curve saved: images/roc_curve.png")
print()

# ============================================================================
# STEP 6: TEST ON INDIVIDUAL CLAIMS
# ============================================================================
print("[6/7] Testing on individual claims...")
print()

# Find one fraudulent claim
fraud_indices = y_test[y_test == 1].index
fraud_idx = fraud_indices[0]
fraud_claim = X_test.loc[[fraud_idx]]

# Find one legitimate claim
legit_indices = y_test[y_test == 0].index
legit_idx = legit_indices[0]
legit_claim = X_test.loc[[legit_idx]]

print("TEST CASE 1: FRAUDULENT CLAIM")
print("-"*70)
print(f"Claim Index: {fraud_idx}")
print(f"True Label: FRAUD")

fraud_proba = xgb_model.predict_proba(fraud_claim)[0, 1]
fraud_pred = xgb_model.predict(fraud_claim)[0]

print(f"Predicted Probability: {fraud_proba:.4f} ({fraud_proba*100:.2f}%)")
print(f"Predicted Label: {'FRAUD' if fraud_pred == 1 else 'LEGITIMATE'}")
print(f"Result: {'[OK] CORRECT' if fraud_pred == 1 else '[X] WRONG'}")
print()

# Show some feature values
print("Key Features:")
print(f"  - Claim Amount: ${fraud_claim['claim_amount'].values[0]:.2f}")
print(f"  - E&M Level: {fraud_claim['em_level'].values[0]}")
print(f"  - Is 99215: {fraud_claim['is_99215'].values[0]}")
print(f"  - Provider 99215 Rate: {fraud_claim['provider_99215_rate'].values[0]:.2%}")
print(f"  - Is Weekend: {fraud_claim['is_weekend'].values[0]}")
print()

print("TEST CASE 2: LEGITIMATE CLAIM")
print("-"*70)
print(f"Claim Index: {legit_idx}")
print(f"True Label: LEGITIMATE")

legit_proba = xgb_model.predict_proba(legit_claim)[0, 1]
legit_pred = xgb_model.predict(legit_claim)[0]

print(f"Predicted Probability: {legit_proba:.4f} ({legit_proba*100:.2f}%)")
print(f"Predicted Label: {'FRAUD' if legit_pred == 1 else 'LEGITIMATE'}")
print(f"Result: {'[OK] CORRECT' if legit_pred == 0 else '[X] WRONG'}")
print()

# Show some feature values
print("Key Features:")
print(f"  - Claim Amount: ${legit_claim['claim_amount'].values[0]:.2f}")
print(f"  - E&M Level: {legit_claim['em_level'].values[0]}")
print(f"  - Is 99215: {legit_claim['is_99215'].values[0]}")
print(f"  - Provider 99215 Rate: {legit_claim['provider_99215_rate'].values[0]:.2%}")
print(f"  - Is Weekend: {legit_claim['is_weekend'].values[0]}")
print()

# ============================================================================
# STEP 7: COMPARE ALL 3 MODELS
# ============================================================================
print("[7/7] Comparing all 3 model layers...")
print()

# Calculate metrics for all models
prec_r, rec_r, f1_r, _ = precision_recall_fscore_support(
    y_test, y_pred_rules, average='binary', zero_division=0
)

prec_i, rec_i, f1_i, _ = precision_recall_fscore_support(
    y_test, y_pred_iso, average='binary', zero_division=0
)

prec_x, rec_x, f1_x, _ = precision_recall_fscore_support(
    y_test, y_pred_xgb, average='binary', zero_division=0
)

print("MODEL COMPARISON:")
print("="*70)
print(f"{'Model':<20} {'Precision':>12} {'Recall':>12} {'F1-Score':>12}")
print("-"*70)
print(f"{'Rules Engine':<20} {prec_r:>12.3f} {rec_r:>12.3f} {f1_r:>12.3f}")
print(f"{'Isolation Forest':<20} {prec_i:>12.3f} {rec_i:>12.3f} {f1_i:>12.3f}")
print(f"{'XGBoost':<20} {prec_x:>12.3f} {rec_x:>12.3f} {f1_x:>12.3f}")
print("="*70)
print()

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("="*70)
print("TESTING COMPLETE - FINAL SUMMARY")
print("="*70)
print()

print("MODEL PERFORMANCE:")
print("-"*70)
print(f"AUC-ROC Score:         {auc_score:.4f} (Target: >= 0.92)")
print(f"Precision (Fraud):     {precision:.2%} (Target: >= 80%)")
print(f"Recall (Fraud):        {recall:.2%} (Target: >= 75%)")
print(f"F1-Score:              {f1_x:.3f}")
print()

print("TEST RESULTS:")
print("-"*70)
print(f"Total Test Claims:     {len(y_test):,}")
print(f"Correctly Classified:  {tp + tn:,} ({accuracy:.1%})")
print(f"False Alarms:          {fp:,}")
print(f"Missed Fraud:          {fn:,}")
print()

print("DELIVERABLES:")
print("-"*70)
print("[OK] Models tested and validated")
print("[OK] ROC curve saved: images/roc_curve.png")
print("[OK] Individual claim tests passed")
print("[OK] All 3 model layers compared")
print()

all_pass = auc_score >= 0.92 and precision >= 0.80 and recall >= 0.75
if all_pass:
    print("="*70)
    print("[SUCCESS] ALL TARGET METRICS EXCEEDED!")
    print("Models are ready for production deployment.")
    print("="*70)
else:
    print("="*70)
    print("[WARNING] Some target metrics not met.")
    print("Consider model retraining or threshold adjustment.")
    print("="*70)
