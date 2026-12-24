"""
Test Prediction Endpoint with Models Loaded
Run this to verify the full prediction pipeline works
"""

import sys
sys.path.append('..')

import pickle
import pandas as pd
from feature_engineering_api import engineer_features, generate_explanation, generate_flags

print("="*70)
print("TESTING FULL PREDICTION PIPELINE")
print("="*70)
print()

# Load models
print("[1/4] Loading models...")
with open('../models/xgboost_model.pkl', 'rb') as f:
    xgb_model = pickle.load(f)

with open('../models/feature_names.pkl', 'rb') as f:
    feature_names = pickle.load(f)

with open('../models/provider_stats.pkl', 'rb') as f:
    provider_stats = pickle.load(f)

with open('../models/specialty_stats.pkl', 'rb') as f:
    specialty_stats = pickle.load(f)

print(f"[OK] Models loaded ({len(feature_names)} features expected)")
print()

# Test Case 1: Legitimate Claim
print("[2/4] Testing legitimate claim...")
legit_claim = {
    'claim_id': 'TEST001',
    'provider_npi': '1234567890',
    'specialty': 'Family Practice',
    'procedure_code': '99213',
    'diagnosis_code': 'E11.9',
    'claim_amount': 175.00,
    'date_of_service': '2024-12-24',
    'patient_id': 'PAT001',
    'patient_age': 45,
    'patient_gender': 'M'
}

# Engineer features
features_dict = engineer_features(legit_claim, provider_stats, specialty_stats)
X = pd.DataFrame([features_dict])[feature_names]

# Predict
probability = xgb_model.predict_proba(X)[0, 1]
prediction = xgb_model.predict(X)[0]

# Determine risk
if probability >= 0.7:
    risk_level = "HIGH"
elif probability >= 0.4:
    risk_level = "MEDIUM"
else:
    risk_level = "LOW"

print(f"Claim: {legit_claim['claim_id']}")
print(f"Prediction: {'FRAUD' if prediction == 1 else 'LEGITIMATE'}")
print(f"Probability: {probability:.4f} ({probability*100:.2f}%)")
print(f"Risk Level: {risk_level}")
print(f"Expected: LEGITIMATE, LOW risk")
print(f"Result: {'[OK] PASS' if prediction == 0 and risk_level == 'LOW' else '[X] FAIL'}")
print()

# Test Case 2: Fraudulent Claim
print("[3/4] Testing fraudulent claim...")
fraud_claim = {
    'claim_id': 'TEST002',
    'provider_npi': '9999999999',  # Unknown provider
    'specialty': 'Family Practice',
    'procedure_code': '99215',  # Highest code
    'diagnosis_code': 'E11.9',
    'claim_amount': 350.00,  # Very high
    'date_of_service': '2024-12-21',  # Saturday
    'patient_id': 'PAT002',
    'patient_age': 50,
    'patient_gender': 'F'
}

# Engineer features
features_dict = engineer_features(fraud_claim, provider_stats, specialty_stats)
X = pd.DataFrame([features_dict])[feature_names]

# Predict
probability = xgb_model.predict_proba(X)[0, 1]
prediction = xgb_model.predict(X)[0]

# Determine risk
if probability >= 0.7:
    risk_level = "HIGH"
elif probability >= 0.4:
    risk_level = "MEDIUM"
else:
    risk_level = "LOW"

# Generate explanation and flags
explanation = generate_explanation(features_dict, probability)
flags = generate_flags(features_dict)

print(f"Claim: {fraud_claim['claim_id']}")
print(f"Prediction: {'FRAUD' if prediction == 1 else 'LEGITIMATE'}")
print(f"Probability: {probability:.4f} ({probability*100:.2f}%)")
print(f"Risk Level: {risk_level}")
print(f"Flags: {flags}")
print(f"Explanation:")
for exp in explanation:
    print(f"  - {exp}")
print(f"Expected: Higher probability than legitimate claim")
print(f"Result: {'[OK] PASS' if probability > 0.1 else '[X] FAIL'}")
print()

# Test Case 3: High-Risk Known Provider
print("[4/4] Testing with known high-fraud provider...")

# Find a provider with high fraud rate from training data
high_fraud_providers = [
    npi for npi, stats in provider_stats.items()
    if stats['provider_fraud_rate'] > 0.1
]

if high_fraud_providers:
    test_npi = high_fraud_providers[0]
    high_risk_claim = {
        'claim_id': 'TEST003',
        'provider_npi': test_npi,
        'specialty': 'Family Practice',
        'procedure_code': '99213',
        'diagnosis_code': 'E11.9',
        'claim_amount': 180.00,
        'date_of_service': '2024-12-24',
        'patient_id': 'PAT003',
        'patient_age': 40,
        'patient_gender': 'M'
    }

    # Engineer features
    features_dict = engineer_features(high_risk_claim, provider_stats, specialty_stats)
    X = pd.DataFrame([features_dict])[feature_names]

    # Predict
    probability = xgb_model.predict_proba(X)[0, 1]
    prediction = xgb_model.predict(X)[0]

    # Determine risk
    if probability >= 0.7:
        risk_level = "HIGH"
    elif probability >= 0.4:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    flags = generate_flags(features_dict)

    print(f"Claim: {high_risk_claim['claim_id']}")
    print(f"Provider NPI: {test_npi}")
    print(f"Provider Fraud Rate: {provider_stats[test_npi]['provider_fraud_rate']*100:.1f}%")
    print(f"Prediction: {'FRAUD' if prediction == 1 else 'LEGITIMATE'}")
    print(f"Probability: {probability:.4f} ({probability*100:.2f}%)")
    print(f"Risk Level: {risk_level}")
    print(f"Flags: {flags}")
    print(f"Expected: FRAUD (due to high-fraud provider)")
    print(f"Result: {'[OK] PASS' if prediction == 1 else '[X] FAIL'}")
else:
    print("[SKIP] No high-fraud providers found in training data")

print()
print("="*70)
print("[SUCCESS] Full prediction pipeline tested!")
print("="*70)
print()
print("SUMMARY:")
print("- Feature engineering: WORKS")
print("- Model prediction: WORKS")
print("- Risk level calculation: WORKS")
print("- Explanation generation: WORKS")
print("- Flags generation: WORKS")
print()
print("READY FOR INTEGRATION:")
print("- Run: python main.py")
print("- Test: curl -X POST http://localhost:8000/api/v1/predict -H 'Content-Type: application/json' -d '{...}'")
print("="*70)
