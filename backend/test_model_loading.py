"""
Test Script: Model Loading and Understanding
Backend Engineer - Task 2.2: Review Models & Feature Engineering

This script tests loading all trained models and understanding their structure.
"""

import pickle
import numpy as np
import pandas as pd

print("="*70)
print("BACKEND ENGINEER - MODEL REVIEW (Task 2.2)")
print("="*70)
print()

# ============================================================================
# STEP 1: LOAD ALL MODEL FILES
# ============================================================================
print("[1/5] Loading all model files...")
print()

try:
    # Load XGBoost model
    with open('../models/xgboost_model.pkl', 'rb') as f:
        xgb_model = pickle.load(f)
    print("[OK] XGBoost model loaded")
    print(f"     Type: {type(xgb_model)}")
    print(f"     Model: {xgb_model.__class__.__name__}")
    print()

    # Load Isolation Forest
    with open('../models/isolation_forest.pkl', 'rb') as f:
        iso_forest = pickle.load(f)
    print("[OK] Isolation Forest loaded")
    print(f"     Type: {type(iso_forest)}")
    print(f"     Model: {iso_forest.__class__.__name__}")
    print(f"     N estimators: {iso_forest.n_estimators}")
    print(f"     Contamination: {iso_forest.contamination}")
    print()

    # Load feature names
    with open('../models/feature_names.pkl', 'rb') as f:
        feature_names = pickle.load(f)
    print("[OK] Feature names loaded")
    print(f"     Type: {type(feature_names)}")
    print(f"     Number of features: {len(feature_names)}")
    print()

    # Load provider statistics
    with open('../models/provider_stats.pkl', 'rb') as f:
        provider_stats = pickle.load(f)
    print("[OK] Provider statistics loaded")
    print(f"     Type: {type(provider_stats)}")
    print(f"     Number of providers: {len(provider_stats)}")
    print(f"     Sample provider NPI: {list(provider_stats.keys())[0]}")
    print()

    # Load specialty statistics
    with open('../models/specialty_stats.pkl', 'rb') as f:
        specialty_stats = pickle.load(f)
    print("[OK] Specialty statistics loaded")
    print(f"     Type: {type(specialty_stats)}")
    print(f"     Number of specialties: {len(specialty_stats)}")
    print(f"     Specialties: {list(specialty_stats.keys())}")
    print()

except Exception as e:
    print(f"[ERROR] Failed to load models: {str(e)}")
    exit(1)

# ============================================================================
# STEP 2: EXAMINE FEATURE NAMES
# ============================================================================
print("[2/5] Examining feature structure...")
print()

print("ALL FEATURES (in order):")
print("-"*70)
for i, feature in enumerate(feature_names, 1):
    print(f"  {i:2d}. {feature}")
print()

# Group features by category
print("FEATURES BY CATEGORY:")
print("-"*70)

basic_features = ['claim_amount', 'patient_age']
em_features = ['em_level', 'is_em_code', 'is_99215', 'is_99214']
temporal_features = ['is_weekend', 'day_of_week', 'month', 'is_holiday']
provider_features = [f for f in feature_names if 'provider' in f or 'diversity' in f or 'high_risk' in f]
specialty_features = [f for f in feature_names if 'specialty' in f]
patient_features = ['patient_gender_binary', 'age_group']
interaction_features = ['high_code_high_amount', 'weekend_high_code']

print(f"Basic Features (2): {basic_features}")
print(f"E&M Code Features (4): {em_features}")
print(f"Temporal Features (4): {temporal_features}")
print(f"Provider Features ({len(provider_features)}): {provider_features}")
print(f"Specialty Features ({len(specialty_features)}): {specialty_features}")
print(f"Patient Features (2): {patient_features}")
print(f"Interaction Features (2): {interaction_features}")
print()

# ============================================================================
# STEP 3: EXAMINE PROVIDER & SPECIALTY STATS
# ============================================================================
print("[3/5] Examining provider and specialty statistics...")
print()

# Sample provider
sample_provider_npi = list(provider_stats.keys())[0]
sample_provider = provider_stats[sample_provider_npi]

print("SAMPLE PROVIDER STATISTICS:")
print("-"*70)
print(f"Provider NPI: {sample_provider_npi}")
for key, value in sample_provider.items():
    print(f"  {key}: {value}")
print()

# Sample specialty
sample_specialty = list(specialty_stats.keys())[0]
sample_spec = specialty_stats[sample_specialty]

print("SAMPLE SPECIALTY STATISTICS:")
print("-"*70)
print(f"Specialty: {sample_specialty}")
for key, value in sample_spec.items():
    print(f"  {key}: {value}")
print()

# ============================================================================
# STEP 4: TEST DUMMY PREDICTION
# ============================================================================
print("[4/5] Testing dummy prediction...")
print()

# Create a fake claim with all 27 features
print("Creating dummy claim with realistic values...")
dummy_features = {
    # Basic
    'claim_amount': 185.50,
    'patient_age': 45,

    # E&M Code
    'em_level': 3,
    'is_em_code': 1,
    'is_99215': 0,
    'is_99214': 0,

    # Temporal
    'is_weekend': 0,
    'day_of_week': 2,  # Wednesday
    'month': 12,
    'is_holiday': 1,

    # Provider (using sample provider stats)
    'provider_volume': sample_provider['provider_volume'],
    'provider_fraud_rate': sample_provider['provider_fraud_rate'],
    'provider_avg_amount': sample_provider['provider_avg_amount'],
    'provider_99215_rate': sample_provider['provider_99215_rate'],
    'provider_patient_diversity': sample_provider['provider_patient_diversity'],
    'diversity_ratio': sample_provider['diversity_ratio'],
    'provider_weekend_rate': sample_provider['provider_weekend_rate'],
    'amount_vs_provider_avg': 185.50 / sample_provider['provider_avg_amount'],
    'provider_em_diversity': sample_provider.get('provider_em_diversity', 3),
    'high_risk_provider': 1 if sample_provider['provider_fraud_rate'] > 0.1 else 0,

    # Specialty
    'specialty_avg_amount': sample_spec['specialty_avg_amount'],
    'amount_vs_specialty_avg': 185.50 / sample_spec['specialty_avg_amount'],
    'specialty_code': 0,

    # Patient
    'patient_gender_binary': 1,
    'age_group': 2,

    # Interaction
    'high_code_high_amount': 0,
    'weekend_high_code': 0
}

# Convert to DataFrame with correct feature order
X_dummy = pd.DataFrame([dummy_features])[feature_names]

print("[OK] Dummy claim created with 27 features")
print()

# Make prediction
try:
    prediction = xgb_model.predict(X_dummy)[0]
    probability = xgb_model.predict_proba(X_dummy)[0, 1]

    print("PREDICTION RESULTS:")
    print("-"*70)
    print(f"Prediction: {prediction} (0=LEGIT, 1=FRAUD)")
    print(f"Fraud Probability: {probability:.4f} ({probability*100:.2f}%)")
    print(f"Prediction Label: {'FRAUD' if prediction == 1 else 'LEGITIMATE'}")

    # Determine risk level
    if probability >= 0.7:
        risk_level = "HIGH"
    elif probability >= 0.4:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    print(f"Risk Level: {risk_level}")
    print()

    print("[OK] Dummy prediction successful!")
    print()

except Exception as e:
    print(f"[ERROR] Prediction failed: {str(e)}")
    print()

# ============================================================================
# STEP 5: DOCUMENT UNDERSTANDING
# ============================================================================
print("[5/5] Documenting understanding...")
print()

print("="*70)
print("UNDERSTANDING SUMMARY")
print("="*70)
print()

print("MODEL ARCHITECTURE:")
print("-"*70)
print("1. XGBoost: Primary supervised classifier")
print("   - Input: 27 features")
print("   - Output: Probability (0.0 - 1.0)")
print("   - Threshold: > 0.5 = FRAUD")
print()
print("2. Isolation Forest: Anomaly detector")
print("   - Input: 27 features")
print("   - Output: -1 (fraud) or 1 (legit)")
print()
print("3. Ensemble: Weighted combination")
print("   - 20% Rules + 20% Isolation + 60% XGBoost")
print()

print("INPUT FEATURES:")
print("-"*70)
print(f"Total: {len(feature_names)} features")
print("Categories:")
print("  - Basic: 2")
print("  - E&M Code: 4")
print("  - Temporal: 4")
print("  - Provider: 11")
print("  - Specialty: 3")
print("  - Patient: 2")
print("  - Interaction: 2")
print()

print("OUTPUT FORMAT:")
print("-"*70)
print("XGBoost returns:")
print("  - predict(): Binary (0 or 1)")
print("  - predict_proba(): Array [[prob_legit, prob_fraud]]")
print("  - Use predict_proba()[:, 1] for fraud probability")
print()
print("Risk Levels:")
print("  - HIGH: probability >= 0.7")
print("  - MEDIUM: 0.4 <= probability < 0.7")
print("  - LOW: probability < 0.4")
print()

print("CRITICAL DEPENDENCIES:")
print("-"*70)
print("1. Provider Statistics (provider_stats.pkl)")
print("   - Needed for 11 provider features")
print("   - Lookup by provider_npi")
print("   - Fallback: Use defaults for unknown providers")
print()
print("2. Specialty Statistics (specialty_stats.pkl)")
print("   - Needed for 3 specialty features")
print("   - Lookup by specialty name")
print("   - Fallback: Use defaults for unknown specialties")
print()

print("="*70)
print("QUESTIONS FOR PERSON 1 (Data & ML Engineer)")
print("="*70)
print()

questions = [
    "1. For NEW providers (not in provider_stats.pkl), what default values should we use?",
    "   Suggested defaults:",
    "   - provider_volume: 0 or 1?",
    "   - provider_fraud_rate: 0.0 or 0.05 (overall average)?",
    "   - provider_avg_amount: 180.0 (overall average)?",
    "",
    "2. For provider features that require HISTORICAL data:",
    "   - How do we handle the FIRST claim from a provider?",
    "   - Should we update provider_stats.pkl after each prediction?",
    "   - Or keep it static from training data?",
    "",
    "3. For amount_vs_provider_avg and amount_vs_specialty_avg:",
    "   - What if provider_avg_amount = 0? Return 1.0?",
    "   - Should we cap extreme ratios (e.g., >3.0 or <0.3)?",
    "",
    "4. For provider_em_diversity:",
    "   - This requires knowing ALL E&M codes a provider has used",
    "   - How to calculate for single claim?",
    "   - Use default value 3 (average)?",
    "",
    "5. For high_risk_provider:",
    "   - Formula: 1 if provider_fraud_rate > 0.1",
    "   - But provider_fraud_rate depends on historical labels",
    "   - For new providers, always 0?",
    "",
    "6. Feature engineering EXACT formulas:",
    "   - Can you provide a COMPLETE feature_engineering_api.py?",
    "   - With EXACT logic matching train_models.py?",
    "   - Including all edge case handling?",
    "",
    "7. Specialty mapping:",
    "   - What specialty codes map to which numbers (0-7)?",
    "   - Is there a specialty_mapping.pkl file?",
]

for question in questions:
    print(question)

print()
print("="*70)
print("API IMPLEMENTATION CHECKLIST")
print("="*70)
print()

checklist = [
    "[ ] Load all models on FastAPI startup (@app.on_event('startup'))",
    "[ ] Store models in global variables or app.state",
    "[ ] Load provider_stats and specialty_stats",
    "[ ] Create feature_engineering_api.py module",
    "[ ] Implement engineer_features(claim_data, provider_stats, specialty_stats)",
    "[ ] Handle unknown providers (use defaults)",
    "[ ] Handle unknown specialties (use defaults)",
    "[ ] Ensure feature order matches feature_names.pkl EXACTLY",
    "[ ] Convert features to DataFrame with correct column order",
    "[ ] Call xgb_model.predict_proba(X)[0, 1] for probability",
    "[ ] Determine risk level (HIGH/MEDIUM/LOW)",
    "[ ] Generate explanation strings based on feature values",
    "[ ] Generate flags list (HIGH_EM_CODE, WEEKEND_SERVICE, etc.)",
    "[ ] Return PredictionResponse with all fields",
    "[ ] Add error handling (try/except)",
    "[ ] Add logging for predictions",
    "[ ] Test with sample claims",
    "[ ] Validate output format matches PredictionResponse model",
]

for item in checklist:
    print(item)

print()
print("="*70)
print("[SUCCESS] Model review complete!")
print("="*70)
print()
print("NEXT STEPS:")
print("1. Get answers to questions from Person 1")
print("2. Create feature_engineering_api.py with exact formulas")
print("3. Implement /api/v1/predict endpoint")
print("4. Test with sample claims")
print("="*70)
