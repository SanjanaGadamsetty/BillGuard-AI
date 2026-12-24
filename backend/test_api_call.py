"""
Test the prediction API endpoint with realistic claims
"""

import requests
import json

API_URL = "http://localhost:8000/api/v1/predict"

print("="*70)
print("TESTING PREDICTION API ENDPOINT")
print("="*70)
print()

# Test Case 1: High-risk fraudulent claim
print("[TEST 1] High-Risk Claim (99215, high amount, weekend)")
print("-"*70)

fraud_claim = {
    "claim_id": "CLM001",
    "provider_npi": "1234567890",
    "specialty": "Family Practice",
    "procedure_code": "99215",  # Highest E&M code
    "diagnosis_code": "E11.9",
    "claim_amount": 245.00,     # High amount
    "date_of_service": "2024-12-21",  # Saturday
    "patient_id": "PAT001",
    "patient_age": 55,
    "patient_gender": "M"
}

print("Request:")
print(json.dumps(fraud_claim, indent=2))
print()

try:
    response = requests.post(API_URL, json=fraud_claim, timeout=10)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("\nResponse:")
        print(f"  Prediction: {result['prediction']}")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Fraud Probability: {result['fraud_probability']:.2%}")
        print(f"  Confidence Score: {result['confidence_score']:.2%}")
        print(f"\n  Flags: {', '.join(result['flags']) if result['flags'] else 'None'}")
        print(f"\n  Explanation:")
        for exp in result['explanation']:
            print(f"    - {exp}")
        print(f"\n  [OK] Test 1 Passed")
    else:
        print(f"\nError: {response.text}")

except requests.exceptions.ConnectionError:
    print("[ERROR] Cannot connect to backend.")
    print("Please start the backend server first:")
    print("  cd backend && python main.py")
except Exception as e:
    print(f"[ERROR] {str(e)}")

print()
print()

# Test Case 2: Low-risk legitimate claim
print("[TEST 2] Low-Risk Claim (99213, normal amount, weekday)")
print("-"*70)

legit_claim = {
    "claim_id": "CLM002",
    "provider_npi": "1234567890",
    "specialty": "Family Practice",
    "procedure_code": "99213",  # Normal E&M code
    "diagnosis_code": "E11.9",
    "claim_amount": 165.00,     # Normal amount
    "date_of_service": "2024-12-24",  # Tuesday
    "patient_id": "PAT002",
    "patient_age": 45,
    "patient_gender": "F"
}

print("Request:")
print(json.dumps(legit_claim, indent=2))
print()

try:
    response = requests.post(API_URL, json=legit_claim, timeout=10)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("\nResponse:")
        print(f"  Prediction: {result['prediction']}")
        print(f"  Risk Level: {result['risk_level']}")
        print(f"  Fraud Probability: {result['fraud_probability']:.2%}")
        print(f"  Confidence Score: {result['confidence_score']:.2%}")
        print(f"\n  Flags: {', '.join(result['flags']) if result['flags'] else 'None'}")
        print(f"\n  Explanation:")
        for exp in result['explanation']:
            print(f"    - {exp}")
        print(f"\n  [OK] Test 2 Passed")
    else:
        print(f"\nError: {response.text}")

except requests.exceptions.ConnectionError:
    print("[ERROR] Cannot connect to backend.")
    print("Please start the backend server first:")
    print("  cd backend && python main.py")
except Exception as e:
    print(f"[ERROR] {str(e)}")

print()
print("="*70)
print("API TESTING COMPLETE")
print("="*70)
print()
print("To test manually with curl:")
print('curl -X POST http://localhost:8000/api/v1/predict \\')
print('  -H "Content-Type: application/json" \\')
print('  -d \'{"claim_id":"CLM001","provider_npi":"1234567890",...}\'')
print()
