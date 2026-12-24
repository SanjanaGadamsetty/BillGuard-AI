"""
Demo claims test — verifies all 3 live-demo scenarios against the running API.
Run from the project root: python backend/test_demo_claims.py
"""

import os
import sys
import json

# Resolve paths before importing main
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BACKEND_DIR)
sys.path.insert(0, BACKEND_DIR)

from fastapi.testclient import TestClient
from main import app

DEMO_FILE = os.path.join(BACKEND_DIR, "demo_claims.json")

PASS = "[PASS]"
FAIL = "[FAIL]"
SEP  = "=" * 70


def _check(label, condition, actual=""):
    if condition:
        print(f"  {PASS} {label}")
        return True
    print(f"  {FAIL} {label}  (actual: {actual})")
    return False


def run_demo_tests():
    with open(DEMO_FILE) as f:
        demo_data = json.load(f)

    total = passed = 0

    with TestClient(app) as client:
        for demo in demo_data["demo_claims"]:
            claim_id = demo["id"]
            scenario = demo["scenario"]
            claim    = demo["claim"]
            expected = demo["expected"]

            print(f"\n{SEP}")
            print(f"  {claim_id}: {scenario}")
            print(SEP)
            print(f"  NPI={claim['provider_npi']}  Code={claim['procedure_code']}"
                  f"  Amount=${claim['claim_amount']:.2f}  Date={claim['date_of_service']}")
            print()

            resp = client.post("/api/v1/predict", json=claim)

            # HTTP status
            total += 1
            if _check("HTTP 200", resp.status_code == 200, resp.status_code):
                passed += 1
            else:
                print(f"  Response body: {resp.text[:300]}")
                continue

            data = resp.json()
            pred       = data.get("prediction", "")
            risk       = data.get("risk_level", "")
            prob       = data.get("fraud_probability", 0.0)
            flags      = data.get("flags", [])
            explanation = data.get("explanation", "")

            # Print full result
            print(f"  Prediction  : {pred}")
            print(f"  Risk Level  : {risk}")
            print(f"  Probability : {prob:.4f}")
            print(f"  Flags       : {flags}")
            print(f"  Explanation : {explanation}")
            print()

            # Prediction
            total += 1
            if _check(f"Prediction == {expected['prediction']}", pred == expected["prediction"], pred):
                passed += 1

            # Risk level
            total += 1
            if _check(f"Risk == {expected['risk_level']}", risk == expected["risk_level"], risk):
                passed += 1

            # Probability bounds
            if "fraud_probability_max" in expected:
                total += 1
                ok = prob <= expected["fraud_probability_max"]
                if _check(f"Probability <= {expected['fraud_probability_max']}", ok, f"{prob:.4f}"):
                    passed += 1

            if "fraud_probability_min" in expected:
                total += 1
                ok = prob >= expected["fraud_probability_min"]
                if _check(f"Probability >= {expected['fraud_probability_min']}", ok, f"{prob:.4f}"):
                    passed += 1

            # Required flags
            if "flags" in expected:
                total += 1
                ok = flags == expected["flags"]
                if _check(f"Flags == {expected['flags']}", ok, str(flags)):
                    passed += 1

            if "flags_must_include" in expected:
                for flag in expected["flags_must_include"]:
                    total += 1
                    if _check(f"Flag '{flag}' present", flag in flags, str(flags)):
                        passed += 1

    print(f"\n{SEP}")
    print(f"  DEMO TEST SUMMARY: {passed}/{total} checks passed")
    if passed == total:
        print(f"  ALL DEMO CLAIMS VERIFIED - READY FOR LIVE DEMO")
    else:
        print(f"  {total - passed} check(s) FAILED - review before demo")
    print(SEP)

    return passed == total


if __name__ == "__main__":
    ok = run_demo_tests()
    sys.exit(0 if ok else 1)
