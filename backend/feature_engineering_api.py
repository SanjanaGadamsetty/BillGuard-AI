"""
Feature Engineering for API Predictions
Matches training pipeline EXACTLY - DO NOT MODIFY without consulting Person 1

This module engineers all 27 features from raw claim data for real-time predictions.
"""

from datetime import datetime
from typing import Dict, Any

# ============================================================================
# CONSTANTS - MUST MATCH TRAINING DATA
# ============================================================================

# E&M Code Mapping
EM_CODE_MAP = {
    '99212': 2,
    '99213': 3,
    '99214': 4,
    '99215': 5
}

# Specialty Code Mapping (from training data)
SPECIALTY_MAPPING = {
    'Cardiology': 0,
    'Dermatology': 1,
    'Emergency Medicine': 2,
    'Family Practice': 3,
    'Internal Medicine': 4,
    'Orthopedic Surgery': 5,
    'Pediatrics': 6,
    'Psychiatry': 7
}

# Default values for UNKNOWN providers
# These represent typical legitimate providers from training data
DEFAULT_PROVIDER_STATS = {
    'provider_volume': 150,              # Median volume
    'provider_fraud_rate': 0.05,         # Overall fraud rate
    'provider_avg_amount': 180.0,        # Overall average
    'provider_99215_rate': 0.15,         # Average 99215 usage
    'provider_patient_diversity': 100,   # Reasonable patient count
    'diversity_ratio': 0.67,             # 100 / 150
    'provider_weekend_rate': 0.34,       # Overall weekend rate
    'provider_em_diversity': 3           # Average E&M codes used
}

# Default values for UNKNOWN specialties
DEFAULT_SPECIALTY_STATS = {
    'specialty_avg_amount': 180.0        # Overall average
}


# ============================================================================
# MAIN FEATURE ENGINEERING FUNCTION
# ============================================================================

def engineer_features(
    raw_claim: Dict[str, Any],
    provider_stats: Dict[str, Dict],
    specialty_stats: Dict[str, Dict]
) -> Dict[str, float]:
    """
    Engineer all 27 features from raw claim data.

    CRITICAL: This function MUST produce features in the SAME way as training!
    Any deviation will cause incorrect predictions.

    Args:
        raw_claim: Dictionary with keys:
            - claim_id (str)
            - provider_npi (str)
            - specialty (str)
            - procedure_code (str)
            - diagnosis_code (str)
            - claim_amount (float)
            - date_of_service (str, format: "YYYY-MM-DD")
            - patient_id (str)
            - patient_age (int)
            - patient_gender (str, "M" or "F")

        provider_stats: Dictionary of provider statistics from training
        specialty_stats: Dictionary of specialty statistics from training

    Returns:
        Dictionary of 27 engineered features (all float64)
    """

    features = {}

    # ========================================================================
    # BASIC FEATURES (2)
    # ========================================================================

    features['claim_amount'] = float(raw_claim['claim_amount'])
    features['patient_age'] = float(raw_claim['patient_age'])

    # ========================================================================
    # E&M CODE FEATURES (4)
    # ========================================================================

    procedure_code = str(raw_claim['procedure_code'])

    # em_level: Map code to level (99212→2, 99213→3, 99214→4, 99215→5, else→0)
    features['em_level'] = float(EM_CODE_MAP.get(procedure_code, 0))

    # is_em_code: Binary flag for E&M codes (starts with '992')
    features['is_em_code'] = 1.0 if procedure_code.startswith('992') else 0.0

    # is_99215: Binary flag for highest E&M code
    features['is_99215'] = 1.0 if procedure_code == '99215' else 0.0

    # is_99214: Binary flag for second-highest E&M code
    features['is_99214'] = 1.0 if procedure_code == '99214' else 0.0

    # ========================================================================
    # TEMPORAL FEATURES (4)
    # ========================================================================

    # Parse date
    service_date = datetime.strptime(raw_claim['date_of_service'], '%Y-%m-%d')

    # day_of_week: 0=Monday, 6=Sunday
    day_of_week = service_date.weekday()
    features['day_of_week'] = float(day_of_week)

    # is_weekend: Binary flag for Saturday (5) or Sunday (6)
    features['is_weekend'] = 1.0 if day_of_week in [5, 6] else 0.0

    # month: 1-12
    features['month'] = float(service_date.month)

    # is_holiday: Simplified - flag for November/December
    features['is_holiday'] = 1.0 if service_date.month in [11, 12] else 0.0

    # ========================================================================
    # PROVIDER FEATURES (10)
    # ========================================================================

    provider_npi = str(raw_claim['provider_npi'])

    # Lookup provider stats — try string key first, then int key (pkl was saved
    # with integer keys from pandas groupby, so both forms may appear).
    if provider_npi in provider_stats:
        prov = provider_stats[provider_npi]
    else:
        try:
            prov = provider_stats[int(provider_npi)]
        except (KeyError, ValueError):
            prov = DEFAULT_PROVIDER_STATS.copy()

    # Provider volume
    features['provider_volume'] = float(prov['provider_volume'])

    # Provider fraud rate
    features['provider_fraud_rate'] = float(prov['provider_fraud_rate'])

    # Provider average amount
    provider_avg_amount = float(prov['provider_avg_amount'])
    features['provider_avg_amount'] = provider_avg_amount

    # Provider 99215 usage rate
    features['provider_99215_rate'] = float(prov['provider_99215_rate'])

    # Provider patient diversity
    features['provider_patient_diversity'] = float(prov['provider_patient_diversity'])

    # Diversity ratio (patients / volume)
    features['diversity_ratio'] = float(prov['diversity_ratio'])

    # Provider weekend rate
    features['provider_weekend_rate'] = float(prov['provider_weekend_rate'])

    # Amount vs provider average (with safety checks)
    if provider_avg_amount > 0:
        ratio = features['claim_amount'] / provider_avg_amount
        # Cap extreme ratios to prevent outliers
        ratio = max(0.1, min(ratio, 10.0))
        features['amount_vs_provider_avg'] = ratio
    else:
        features['amount_vs_provider_avg'] = 1.0

    # Provider E&M diversity (may not be in all provider records)
    features['provider_em_diversity'] = float(prov.get('provider_em_diversity', 3))

    # High-risk provider flag (fraud rate > 10%)
    features['high_risk_provider'] = 1.0 if prov['provider_fraud_rate'] > 0.1 else 0.0

    # ========================================================================
    # SPECIALTY FEATURES (3)
    # ========================================================================

    specialty = str(raw_claim['specialty'])

    # Lookup specialty stats (use defaults if not found)
    if specialty in specialty_stats:
        spec = specialty_stats[specialty]
    else:
        spec = DEFAULT_SPECIALTY_STATS.copy()

    # Specialty average amount
    specialty_avg_amount = float(spec['specialty_avg_amount'])
    features['specialty_avg_amount'] = specialty_avg_amount

    # Amount vs specialty average (with safety checks)
    if specialty_avg_amount > 0:
        ratio = features['claim_amount'] / specialty_avg_amount
        # Cap extreme ratios
        ratio = max(0.1, min(ratio, 10.0))
        features['amount_vs_specialty_avg'] = ratio
    else:
        features['amount_vs_specialty_avg'] = 1.0

    # Specialty code (numerical encoding)
    features['specialty_code'] = float(SPECIALTY_MAPPING.get(specialty, 0))

    # ========================================================================
    # PATIENT FEATURES (2)
    # ========================================================================

    # Patient gender binary (1 = Male, 0 = Female)
    patient_gender = str(raw_claim['patient_gender']).upper()
    features['patient_gender_binary'] = 1.0 if patient_gender == 'M' else 0.0

    # Age group (binned age)
    patient_age = raw_claim['patient_age']
    if patient_age <= 18:
        age_group = 0
    elif patient_age <= 35:
        age_group = 1
    elif patient_age <= 50:
        age_group = 2
    elif patient_age <= 65:
        age_group = 3
    else:
        age_group = 4
    features['age_group'] = float(age_group)

    # ========================================================================
    # INTERACTION FEATURES (2)
    # ========================================================================

    # High code + high amount interaction
    high_code = features['em_level'] >= 4
    high_amount = features['claim_amount'] > 180
    features['high_code_high_amount'] = 1.0 if (high_code and high_amount) else 0.0

    # Weekend × E&M level interaction
    features['weekend_high_code'] = features['is_weekend'] * features['em_level']

    # ========================================================================
    # VALIDATION - Ensure all values are float64 and no NaN/Inf
    # ========================================================================

    for key, value in features.items():
        # Convert to float if not already
        if not isinstance(value, float):
            features[key] = float(value)

        # Replace NaN or Inf with 0
        if not (-1e10 < value < 1e10):  # Catch NaN and Inf
            features[key] = 0.0

    return features


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_features(features: Dict[str, float], expected_count: int = 27) -> bool:
    """
    Validate that engineered features are correct.

    Args:
        features: Dictionary of engineered features
        expected_count: Expected number of features (default: 27)

    Returns:
        True if valid, raises ValueError if not
    """

    # Check feature count
    if len(features) != expected_count:
        raise ValueError(
            f"Expected {expected_count} features, got {len(features)}"
        )

    # Check for NaN or Inf
    for key, value in features.items():
        if not isinstance(value, (int, float)):
            raise ValueError(f"Feature {key} is not numeric: {type(value)}")

        if not (-1e10 < value < 1e10):
            raise ValueError(f"Feature {key} has invalid value: {value}")

    return True


def get_feature_names_ordered() -> list:
    """
    Returns the EXACT feature order expected by the model.

    CRITICAL: This order MUST match the order in feature_names.pkl
    If you change this, predictions will be WRONG!

    Returns:
        List of 27 feature names in the correct order
    """
    return [
        # Basic (2)
        'claim_amount',
        'patient_age',

        # E&M Code (4)
        'em_level',
        'is_em_code',
        'is_99215',
        'is_99214',

        # Temporal (4)
        'is_weekend',
        'day_of_week',
        'month',
        'is_holiday',

        # Provider (10)
        'provider_volume',
        'provider_fraud_rate',
        'provider_avg_amount',
        'provider_99215_rate',
        'provider_patient_diversity',
        'diversity_ratio',
        'provider_weekend_rate',

        # Specialty (3)
        'specialty_avg_amount',
        'amount_vs_specialty_avg',
        'specialty_code',

        # Patient (2)
        'patient_gender_binary',
        'age_group',

        # Interaction (2)
        'high_code_high_amount',
        'weekend_high_code',

        # Provider (3 more - must be at end to match training)
        'amount_vs_provider_avg',
        'provider_em_diversity',
        'high_risk_provider'
    ]


# ============================================================================
# EXPLANATION & FLAGS GENERATION
# ============================================================================

def generate_explanation(features: Dict[str, float], probability: float) -> list:
    """
    Generate human-readable explanation for prediction.

    Args:
        features: Dictionary of engineered features
        probability: Fraud probability (0.0-1.0)

    Returns:
        List of explanation strings
    """
    explanations = []

    # Check for high E&M code usage
    if features['is_99215'] == 1.0:
        rate = features['provider_99215_rate'] * 100
        explanations.append(
            f"Provider uses 99215 code at {rate:.1f}% rate (average is 15%)"
        )

    # Check for amount deviation
    if features['amount_vs_specialty_avg'] > 1.5:
        ratio = features['amount_vs_specialty_avg']
        explanations.append(
            f"Claim amount is {ratio:.1f}x higher than specialty average"
        )
    elif features['amount_vs_specialty_avg'] < 0.7:
        ratio = features['amount_vs_specialty_avg']
        explanations.append(
            f"Claim amount is {ratio:.1f}x lower than specialty average"
        )

    # Check for weekend billing
    if features['is_weekend'] == 1.0:
        explanations.append(
            "Service billed on weekend (higher fraud risk pattern)"
        )

    # Check for high-risk provider
    if features['high_risk_provider'] == 1.0:
        rate = features['provider_fraud_rate'] * 100
        explanations.append(
            f"Provider has historical fraud rate of {rate:.1f}% (threshold: 10%)"
        )

    # Check for high volume provider
    if features['provider_volume'] > 300:
        vol = int(features['provider_volume'])
        explanations.append(
            f"High-volume provider with {vol} claims"
        )

    # If no specific flags but high probability
    if not explanations and probability > 0.5:
        explanations.append(
            "Multiple subtle risk factors detected by ML model"
        )

    # If low probability and no flags
    if not explanations and probability <= 0.5:
        explanations.append(
            "No significant fraud indicators detected"
        )

    return explanations


def generate_flags(features: Dict[str, float]) -> list:
    """
    Generate list of risk flags.

    Args:
        features: Dictionary of engineered features

    Returns:
        List of flag strings
    """
    flags = []

    if features['is_99215'] == 1.0:
        flags.append("HIGH_EM_CODE")

    if features['is_weekend'] == 1.0:
        flags.append("WEEKEND_SERVICE")

    if features['amount_vs_specialty_avg'] > 1.5:
        flags.append("AMOUNT_DEVIATION")

    if features['high_risk_provider'] == 1.0:
        flags.append("HIGH_RISK_PROVIDER")

    if features['provider_99215_rate'] > 0.5:
        flags.append("HIGH_99215_USAGE")

    if features['provider_volume'] > 300:
        flags.append("HIGH_VOLUME_PROVIDER")

    if features['high_code_high_amount'] == 1.0:
        flags.append("HIGH_CODE_HIGH_AMOUNT")

    return flags


# ============================================================================
# TESTING HELPER
# ============================================================================

def test_feature_engineering():
    """
    Quick test to verify feature engineering works.
    Run this to test: python -c "from feature_engineering_api import test_feature_engineering; test_feature_engineering()"
    """

    # Sample claim
    test_claim = {
        'claim_id': 'TEST001',
        'provider_npi': '1234567890',
        'specialty': 'Family Practice',
        'procedure_code': '99213',
        'diagnosis_code': 'E11.9',
        'claim_amount': 185.50,
        'date_of_service': '2024-12-24',
        'patient_id': 'PAT001',
        'patient_age': 45,
        'patient_gender': 'M'
    }

    # Empty stats (will use defaults)
    provider_stats = {}
    specialty_stats = {}

    # Engineer features
    features = engineer_features(test_claim, provider_stats, specialty_stats)

    # Validate
    validate_features(features)

    print("[OK] Feature engineering test passed!")
    print(f"   Generated {len(features)} features")
    print(f"   Sample features: claim_amount={features['claim_amount']}, "
          f"em_level={features['em_level']}, is_weekend={features['is_weekend']}")

    return features


if __name__ == '__main__':
    # Run test if executed directly
    test_feature_engineering()
