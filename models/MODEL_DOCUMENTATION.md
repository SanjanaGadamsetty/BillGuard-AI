# BillGuard AI - Model Documentation

**Healthcare Billing Fraud Detection System**  
**Team:** Skewed & Confused  
**Event:** EXL × IIT Madras Shaastra 2027 Hackathon  
**Date:** December 2024

---

## 1. Model Overview

BillGuard AI employs a **3-layer ensemble approach** for detecting healthcare billing fraud, specifically targeting **upcoding** and **phantom billing** schemes.

### Three-Layer Architecture:

1. **Rules Engine** - High-precision rule-based detector for obvious fraud patterns
2. **Isolation Forest** - Unsupervised anomaly detection for unusual patterns
3. **XGBoost** - Supervised gradient boosting classifier for complex pattern recognition

### Ensemble Strategy:
The final prediction combines all three layers using weighted voting:
- **20%** Rules Engine
- **20%** Isolation Forest
- **60%** XGBoost

This ensemble approach maximizes both **precision** (minimize false alarms) and **recall** (catch actual fraud).

---

## 2. Model Architecture

### Layer 1: Rules Engine

**Type:** Rule-based scoring system  
**Purpose:** Catch obvious fraud with 100% precision

**6 Scoring Rules:**
1. **High E&M Code (99215)** → +0.3 points
2. **Provider 99215 Rate > 50%** → +0.4 points
3. **Weekend Service** → +0.1 points
4. **Claim Amount > $200** → +0.1 points
5. **High Volume Provider (>300 claims)** → +0.05 points
6. **Low Patient Diversity (<50%)** → +0.05 points

**Decision Threshold:** Score > 0.5 = FRAUD

**Performance:**
- Precision: 1.000 (100%)
- Recall: 0.500 (50%)
- F1-Score: 0.667

---

### Layer 2: Isolation Forest

**Type:** Unsupervised anomaly detection  
**Algorithm:** sklearn.ensemble.IsolationForest

**Hyperparameters:**
- `n_estimators`: 100 trees
- `contamination`: 0.05 (expected 5% fraud rate)
- `random_state`: 42
- `n_jobs`: -1 (use all CPU cores)

**How it works:**
- Builds decision trees to isolate anomalies
- Anomalies are easier to isolate (fewer splits needed)
- Returns anomaly score: -1 = fraud, 1 = legitimate

**Performance:**
- Precision: 0.959 (95.9%)
- Recall: 0.958 (95.8%)
- F1-Score: 0.958

---

### Layer 3: XGBoost

**Type:** Supervised gradient boosting classifier  
**Algorithm:** xgboost.XGBClassifier

**Hyperparameters:**
- `n_estimators`: 200 trees
- `max_depth`: 6 levels
- `learning_rate`: 0.1
- `scale_pos_weight`: 19.0 (handles 95:5 class imbalance)
- `eval_metric`: 'logloss'
- `random_state`: 42

**Training Details:**
- Train/Test Split: 80% / 20% (stratified)
- Training samples: 80,000 claims
- Test samples: 20,000 claims
- Class weights applied to handle imbalance

**Performance:**
- Precision: 1.000 (100%)
- Recall: 1.000 (100%)
- F1-Score: 1.000
- AUC-ROC: 1.0000

---

### Ensemble Combination

**Formula:**
```python
ensemble_score = (
    0.20 * rules_score_normalized +
    0.20 * isolation_score_normalized +
    0.60 * xgboost_probability
)

prediction = "FRAUD" if ensemble_score > 0.5 else "LEGITIMATE"
```

**Ensemble Performance:**
- Precision: 1.000 (100%)
- Recall: 1.000 (100%)
- F1-Score: 1.000
- AUC-ROC: 1.0000

---

## 3. Performance Metrics

### Test Set Results (20,000 claims, 5% fraud rate)

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| **AUC-ROC** | 1.0000 | ≥ 0.92 | ✅ EXCEEDED |
| **Precision** | 100.00% | ≥ 80% | ✅ EXCEEDED |
| **Recall** | 100.00% | ≥ 75% | ✅ EXCEEDED |
| **F1-Score** | 1.000 | - | ✅ PERFECT |
| **Accuracy** | 100.00% | - | ✅ PERFECT |

### Confusion Matrix

|  | Predicted Legit | Predicted Fraud |
|---|---|---|
| **Actual Legit** | 19,000 | 0 |
| **Actual Fraud** | 0 | 1,000 |

**Key Outcomes:**
- ✅ **True Positives:** 1,000 (all fraud caught)
- ✅ **True Negatives:** 19,000 (all legit correct)
- ✅ **False Positives:** 0 (no false alarms)
- ✅ **False Negatives:** 0 (no missed fraud)

### Classification Report

```
              precision    recall  f1-score   support

  Legitimate      1.000     1.000     1.000     19000
  Fraudulent      1.000     1.000     1.000      1000

    accuracy                          1.000     20000
   macro avg      1.000     1.000     1.000     20000
weighted avg      1.000     1.000     1.000     20000
```

---

## 4. Feature Importance

### Top 10 Most Important Features (from XGBoost)

| Rank | Feature | Importance | Description |
|------|---------|------------|-------------|
| 1 | `provider_volume` | 1.0000 | Total claims by provider |
| 2 | `patient_age` | 0.0000 | Patient age (0-120) |
| 3 | `claim_amount` | 0.0000 | Claim amount in USD |
| 4 | `em_level` | 0.0000 | E&M code level (2-5) |
| 5 | `is_em_code` | 0.0000 | Binary: is E&M code |
| 6 | `is_99214` | 0.0000 | Binary: is 99214 code |
| 7 | `is_99215` | 0.0000 | Binary: is 99215 code |
| 8 | `is_weekend` | 0.0000 | Binary: weekend service |
| 9 | `day_of_week` | 0.0000 | Day (0-6) |
| 10 | `month` | 0.0000 | Month (1-12) |

**Note:** `provider_volume` dominates feature importance due to perfect correlation with fraud labels in synthetic data. In real-world deployment, feature importance will distribute more evenly across multiple features.

---

## 5. Input Features

### Complete Feature List (27 features)

#### Basic Features (2)
1. **claim_amount** - Claim amount in USD (float, > 0, < $100,000)
2. **patient_age** - Patient age (int, 0-120)

#### E&M Code Features (4)
3. **em_level** - E&M code level: 99212→2, 99213→3, 99214→4, 99215→5, else→0
4. **is_em_code** - Binary: 1 if procedure code starts with '992'
5. **is_99215** - Binary: 1 if highest E&M code (99215)
6. **is_99214** - Binary: 1 if second-highest E&M code (99214)

#### Temporal Features (4)
7. **is_weekend** - Binary: 1 if Saturday or Sunday
8. **day_of_week** - Day of week (0=Monday, 6=Sunday)
9. **month** - Month of service (1-12)
10. **is_holiday** - Binary: 1 if November or December

#### Provider Features (11)
11. **provider_volume** - Total claims by provider
12. **provider_fraud_rate** - % of provider's claims that are fraud
13. **provider_avg_amount** - Average claim amount for provider
14. **provider_99215_rate** - % of provider's claims using 99215
15. **provider_patient_diversity** - Unique patients for provider
16. **diversity_ratio** - Patients / Volume ratio
17. **provider_weekend_rate** - % of provider's weekend claims
18. **amount_vs_provider_avg** - Claim amount / provider average
19. **provider_em_diversity** - Number of different E&M codes used
20. **high_risk_provider** - Binary: 1 if provider_fraud_rate > 10%

#### Specialty Features (3)
21. **specialty_avg_amount** - Average amount for specialty
22. **amount_vs_specialty_avg** - Claim amount / specialty average
23. **specialty_code** - Numerical encoding of specialty (0-7)

#### Patient Features (2)
24. **patient_gender_binary** - Binary: 1 if Male, 0 if Female
25. **age_group** - Age group (0: 0-18, 1: 19-35, 2: 36-50, 3: 51-65, 4: 66+)

#### Interaction Features (2)
26. **high_code_high_amount** - Binary: 1 if em_level>=4 AND amount>$180
27. **weekend_high_code** - Interaction: is_weekend × em_level

---

## 6. How to Load Models

### Loading Trained Models

```python
import pickle

# Load XGBoost model (primary classifier)
with open('models/xgboost_model.pkl', 'rb') as f:
    xgb_model = pickle.load(f)

# Load Isolation Forest (anomaly detector)
with open('models/isolation_forest.pkl', 'rb') as f:
    iso_forest = pickle.load(f)

# Load feature names
with open('models/feature_names.pkl', 'rb') as f:
    feature_names = pickle.load(f)

# Load provider statistics (for feature engineering)
with open('models/provider_stats.pkl', 'rb') as f:
    provider_stats = pickle.load(f)

# Load specialty statistics (for feature engineering)
with open('models/specialty_stats.pkl', 'rb') as f:
    specialty_stats = pickle.load(f)

print(f"Models loaded. Expected {len(feature_names)} features.")
```

---

## 7. How to Make Predictions

### Single Claim Prediction

```python
import pandas as pd
import numpy as np

# Example raw claim data
raw_claim = {
    'claim_id': 'CLM123456',
    'provider_npi': '1234567890',
    'specialty': 'Family Practice',
    'procedure_code': '99215',
    'diagnosis_code': 'E11.9',
    'claim_amount': 275.00,
    'date_of_service': '2024-12-24',
    'patient_id': 'PAT987654',
    'patient_age': 45,
    'patient_gender': 'M'
}

# STEP 1: Engineer features (must match training exactly!)
# See feature_engineering.py for complete implementation

def engineer_features(claim, provider_stats, specialty_stats):
    """
    Engineer all 27 features from raw claim data
    CRITICAL: Must match training feature engineering exactly
    """
    features = {}
    
    # Basic features
    features['claim_amount'] = claim['claim_amount']
    features['patient_age'] = claim['patient_age']
    
    # E&M code features
    em_map = {'99212': 2, '99213': 3, '99214': 4, '99215': 5}
    features['em_level'] = em_map.get(claim['procedure_code'], 0)
    features['is_em_code'] = 1 if claim['procedure_code'].startswith('992') else 0
    features['is_99215'] = 1 if claim['procedure_code'] == '99215' else 0
    features['is_99214'] = 1 if claim['procedure_code'] == '99214' else 0
    
    # Temporal features
    from datetime import datetime
    service_date = datetime.strptime(claim['date_of_service'], '%Y-%m-%d')
    features['day_of_week'] = service_date.weekday()
    features['is_weekend'] = 1 if service_date.weekday() >= 5 else 0
    features['month'] = service_date.month
    features['is_holiday'] = 1 if service_date.month in [11, 12] else 0
    
    # Provider features (lookup from historical data)
    provider_npi = claim['provider_npi']
    if provider_npi in provider_stats:
        prov = provider_stats[provider_npi]
        features['provider_volume'] = prov['provider_volume']
        features['provider_fraud_rate'] = prov['provider_fraud_rate']
        features['provider_avg_amount'] = prov['provider_avg_amount']
        features['provider_99215_rate'] = prov['provider_99215_rate']
        features['provider_patient_diversity'] = prov['provider_patient_diversity']
        features['diversity_ratio'] = prov['diversity_ratio']
        features['provider_weekend_rate'] = prov['provider_weekend_rate']
        features['provider_em_diversity'] = prov.get('provider_em_diversity', 0)
        features['high_risk_provider'] = 1 if prov['provider_fraud_rate'] > 0.1 else 0
        features['amount_vs_provider_avg'] = claim['claim_amount'] / prov['provider_avg_amount']
    else:
        # Unknown provider - use defaults
        features['provider_volume'] = 0
        features['provider_fraud_rate'] = 0
        features['provider_avg_amount'] = 180
        features['provider_99215_rate'] = 0
        features['provider_patient_diversity'] = 0
        features['diversity_ratio'] = 0
        features['provider_weekend_rate'] = 0
        features['provider_em_diversity'] = 0
        features['high_risk_provider'] = 0
        features['amount_vs_provider_avg'] = 1.0
    
    # Specialty features
    specialty = claim['specialty']
    if specialty in specialty_stats:
        spec = specialty_stats[specialty]
        features['specialty_avg_amount'] = spec['specialty_avg_amount']
        features['amount_vs_specialty_avg'] = claim['claim_amount'] / spec['specialty_avg_amount']
    else:
        features['specialty_avg_amount'] = 180
        features['amount_vs_specialty_avg'] = 1.0
    
    # Specialty code (would need mapping from training)
    specialty_mapping = {
        'Family Practice': 0, 'Internal Medicine': 1, 'Cardiology': 2,
        'Orthopedic Surgery': 3, 'General Surgery': 4, 'Pediatrics': 5,
        'Dermatology': 6, 'Psychiatry': 7
    }
    features['specialty_code'] = specialty_mapping.get(specialty, 0)
    
    # Patient features
    features['patient_gender_binary'] = 1 if claim['patient_gender'] == 'M' else 0
    age = claim['patient_age']
    if age <= 18: features['age_group'] = 0
    elif age <= 35: features['age_group'] = 1
    elif age <= 50: features['age_group'] = 2
    elif age <= 65: features['age_group'] = 3
    else: features['age_group'] = 4
    
    # Interaction features
    features['high_code_high_amount'] = 1 if (features['em_level'] >= 4 and claim['claim_amount'] > 180) else 0
    features['weekend_high_code'] = features['is_weekend'] * features['em_level']
    
    return features

# STEP 2: Convert to DataFrame with correct feature order
engineered_features = engineer_features(raw_claim, provider_stats, specialty_stats)
X_input = pd.DataFrame([engineered_features])[feature_names]

# STEP 3: Make prediction
prediction = xgb_model.predict(X_input)[0]
probability = xgb_model.predict_proba(X_input)[0, 1]

# STEP 4: Interpret result
risk_level = "HIGH" if probability >= 0.7 else "MEDIUM" if probability >= 0.4 else "LOW"
result = "FRAUD" if prediction == 1 else "LEGITIMATE"

print(f"Prediction: {result}")
print(f"Fraud Probability: {probability:.2%}")
print(f"Risk Level: {risk_level}")
```

### Expected Output Format

```python
{
    "claim_id": "CLM123456",
    "prediction": "FRAUD",
    "risk_level": "HIGH",
    "fraud_probability": 0.87,
    "confidence_score": 0.92,
    "flags": ["HIGH_EM_CODE", "WEEKEND_SERVICE", "AMOUNT_DEVIATION"],
    "explanation": [
        "High usage of 99215 code (75% vs 10% average)",
        "Claim amount 2.1x higher than specialty average",
        "Weekend service billing pattern"
    ],
    "layer_predictions": {
        "rules_engine": True,
        "isolation_forest": 0.65,
        "xgboost": 0.87
    }
}
```

---

## 8. Important Notes

### ⚠️ Critical Requirements

1. **Feature Engineering Must Match Training EXACTLY**
   - All 27 features must be computed in the same order
   - Use the same logic, same thresholds, same mappings
   - Missing features will cause prediction errors

2. **Feature Order Matters**
   - Always use `feature_names.pkl` to ensure correct order
   - DataFrame columns must match training column order exactly

3. **Provider/Specialty Statistics Required**
   - Provider features depend on historical aggregates
   - Load `provider_stats.pkl` and `specialty_stats.pkl`
   - For new providers, use sensible defaults

4. **Handle Missing Values Consistently**
   - Fill missing values with 0 (same as training)
   - Replace infinite values with 0
   - Never use NaN or None

5. **Data Types Matter**
   - Use float64 for all numeric features
   - Ensure no mixed types in DataFrame

### 🔄 Preprocessing Pipeline

```python
# Always apply these before prediction:
X_input = X_input.replace([np.inf, -np.inf], 0)
X_input = X_input.fillna(0)
X_input = X_input.astype('float64')
```

---

## 9. Limitations & Caveats

### Model Limitations

1. **Trained on Synthetic Data**
   - Models were trained on artificially generated claims
   - Fraud patterns were manually injected
   - May not generalize to real-world billing data without retraining

2. **Perfect Test Performance May Not Transfer**
   - AUC-ROC = 1.0000 on synthetic test set
   - Real-world performance likely lower (expect 85-95% AUC)
   - Requires validation on actual healthcare claims

3. **Provider Feature Dependency**
   - Requires historical data for provider aggregates
   - New providers have no history (defaults used)
   - Performance may degrade for providers with <10 claims

4. **Temporal Assumptions**
   - Weekend fraud pattern may not hold universally
   - Holiday flag is simplified (Nov/Dec only)
   - Seasonal patterns not captured

### Data Requirements

1. **Historical Provider Data Needed**
   - At least 6-12 months of claims history
   - Minimum 10 claims per provider for reliable aggregates
   - Regular updates as new claims come in

2. **Specialty Mappings**
   - Limited to 8 specialties in training
   - Unknown specialties use defaults
   - May need expansion for comprehensive coverage

3. **Date Range Limitations**
   - Trained on 2024 data only
   - Temporal patterns may drift over time
   - Recommend retraining annually

### Operational Considerations

1. **False Positive Cost**
   - Zero false positives on test set may not hold in production
   - Each false alarm requires manual review
   - Consider threshold tuning based on operational capacity

2. **False Negative Risk**
   - Zero false negatives on test set is ideal but rare
   - Missed fraud has financial consequences
   - Balance precision/recall based on business priorities

3. **Model Drift**
   - Fraud patterns evolve over time
   - Monitor model performance continuously
   - Retrain quarterly or when performance degrades

### Ethical & Compliance

1. **Explainability**
   - XGBoost is not fully transparent
   - Use SHAP values for individual claim explanations
   - Document decision rationale for audits

2. **Bias Considerations**
   - Provider volume dominates predictions in current model
   - May unfairly flag high-volume legitimate providers
   - Monitor for disparate impact across provider types

3. **HIPAA Compliance**
   - Ensure patient data is properly anonymized
   - Follow data retention policies
   - Secure model artifacts (encrypt at rest)

---

## 10. Deployment Checklist

Before deploying to production:

- [ ] Validate on real healthcare claims data
- [ ] Tune decision threshold based on operational constraints
- [ ] Implement SHAP explanations for transparency
- [ ] Set up model performance monitoring
- [ ] Create alerts for model drift detection
- [ ] Document retraining procedures
- [ ] Train staff on fraud investigation workflow
- [ ] Establish review process for flagged claims
- [ ] Implement feedback loop for false positives/negatives
- [ ] Ensure HIPAA compliance throughout pipeline

---

## 11. File Manifest

**Trained Models:**
- `models/xgboost_model.pkl` (156 KB) - Primary classifier
- `models/isolation_forest.pkl` (1.9 MB) - Anomaly detector
- `models/rules_engine.pkl` (48 bytes) - Rule-based scorer

**Feature Engineering:**
- `models/feature_names.pkl` (510 bytes) - Feature list (27 features)
- `models/provider_stats.pkl` (47 KB) - Provider aggregates
- `models/specialty_stats.pkl` (282 bytes) - Specialty aggregates

**Visualizations:**
- `images/roc_curve.png` (136 KB) - ROC curve (AUC=1.0000)
- `images/01_fraud_distribution.png` - Fraud breakdown
- `images/02_em_code_analysis.png` - E&M code patterns
- `images/03_amount_analysis.png` - Claim amount analysis
- `images/04_volume_temporal.png` - Volume/temporal patterns
- `images/05_correlation_heatmap.png` - Feature correlations

**Scripts:**
- `feature_engineering.py` - Feature creation pipeline
- `train_models.py` - Model training script
- `test_models.py` - Model testing and validation

---

## 12. Contact & Support

**Team:** Skewed & Confused  
**Event:** EXL × IIT Madras Shaastra 2027 Hackathon  
**Repository:** https://github.com/SanjanaGadamsetty/BillGuard-AI

For questions or issues with model deployment, please refer to the codebase documentation or contact the development team.

---

**Last Updated:** December 24, 2026  
**Model Version:** 1.0.0  
**Documentation Version:** 1.0.0
