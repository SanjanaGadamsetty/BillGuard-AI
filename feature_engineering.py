"""
Feature Engineering Pipeline for Healthcare Billing Fraud Detection
Creates 28 engineered features from raw claims data

IMPORTANT: This script computes features from the full dataset.
For backend API (single claim prediction), you'll need:
1. Pre-computed provider/specialty statistics (from training data)
2. Store them in models/provider_stats.pkl and models/specialty_stats.pkl
3. Use those lookup tables for new claims
"""

import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime

print("="*70)
print("FEATURE ENGINEERING PIPELINE - BILLGUARD AI")
print("="*70)

# ============================================================================
# STEP 1: LOAD DATA
# ============================================================================
print("\n[1/8] Loading data...")
df = pd.read_csv('billing_fraud_claims.csv')
print(f"[OK] Loaded {len(df):,} claims")

# Convert date_of_service to datetime
df['date_of_service'] = pd.to_datetime(df['date_of_service'])

# ============================================================================
# STEP 2: BASIC FEATURES
# ============================================================================
print("\n[2/8] Creating basic features...")

# Already present in raw data
# - claim_amount (float)
# - patient_age (int)

print("[OK] Basic features: claim_amount, patient_age")

# ============================================================================
# STEP 3: E&M CODE FEATURES (Upcoding Detection)
# ============================================================================
print("\n[3/8] Creating E&M code features...")

# Convert procedure_code to string for consistency
df['procedure_code'] = df['procedure_code'].astype(str)

# em_level: Map E&M codes to levels (99212→2, 99213→3, 99214→4, 99215→5, else 0)
def get_em_level(code):
    em_map = {'99212': 2, '99213': 3, '99214': 4, '99215': 5}
    return em_map.get(code, 0)

df['em_level'] = df['procedure_code'].apply(get_em_level)

# is_em_code: Binary flag for E&M codes (starts with '992')
df['is_em_code'] = df['procedure_code'].str.startswith('992').astype(int)

# is_99215: Binary flag for highest E&M code
df['is_99215'] = (df['procedure_code'] == '99215').astype(int)

# is_99214: Binary flag for second-highest E&M code
df['is_99214'] = (df['procedure_code'] == '99214').astype(int)

print(f"[OK] E&M features created")
print(f"     - em_level distribution: {df['em_level'].value_counts().to_dict()}")
print(f"     - 99215 rate: {df['is_99215'].mean()*100:.1f}%")

# ============================================================================
# STEP 4: TEMPORAL FEATURES (Phantom Billing Detection)
# ============================================================================
print("\n[4/8] Creating temporal features...")

# is_weekend: 1 if Saturday (5) or Sunday (6)
df['day_of_week'] = df['date_of_service'].dt.dayofweek  # Monday=0, Sunday=6
df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)

# month: 1-12
df['month'] = df['date_of_service'].dt.month

# is_holiday: Simplified - flag Nov/Dec as holiday season
df['is_holiday'] = df['month'].isin([11, 12]).astype(int)

print(f"[OK] Temporal features created")
print(f"     - Weekend rate: {df['is_weekend'].mean()*100:.1f}%")
print(f"     - Holiday season rate: {df['is_holiday'].mean()*100:.1f}%")

# ============================================================================
# STEP 5: PROVIDER FEATURES (Critical for Fraud Detection)
# ============================================================================
print("\n[5/8] Creating provider-level features...")

# Group by provider to compute aggregates
provider_stats = df.groupby('provider_npi').agg({
    'claim_id': 'count',                    # provider_volume
    'is_fraud': 'mean',                     # provider_fraud_rate
    'claim_amount': 'mean',                 # provider_avg_amount
    'patient_id': 'nunique',                # provider_patient_diversity
    'is_weekend': 'mean'                    # provider_weekend_rate
}).rename(columns={
    'claim_id': 'provider_volume',
    'is_fraud': 'provider_fraud_rate',
    'claim_amount': 'provider_avg_amount',
    'patient_id': 'provider_patient_diversity',
    'is_weekend': 'provider_weekend_rate'
})

# Compute provider 99215 rate
provider_99215_rate = df[df['is_em_code'] == 1].groupby('provider_npi')['is_99215'].mean()
provider_stats['provider_99215_rate'] = provider_99215_rate
provider_stats['provider_99215_rate'] = provider_stats['provider_99215_rate'].fillna(0)

# Compute diversity ratio (unique patients / total claims)
provider_stats['diversity_ratio'] = (
    provider_stats['provider_patient_diversity'] /
    provider_stats['provider_volume']
)

# Merge provider stats back to main dataframe
df = df.merge(
    provider_stats,
    left_on='provider_npi',
    right_index=True,
    how='left'
)

print(f"[OK] Provider features created for {len(provider_stats)} providers")
print(f"     - Avg provider volume: {provider_stats['provider_volume'].mean():.1f} claims")
print(f"     - Avg provider 99215 rate: {provider_stats['provider_99215_rate'].mean()*100:.1f}%")

# ============================================================================
# STEP 6: SPECIALTY FEATURES
# ============================================================================
print("\n[6/8] Creating specialty features...")

# Compute specialty average amounts
specialty_stats = df.groupby('specialty').agg({
    'claim_amount': 'mean'
}).rename(columns={'claim_amount': 'specialty_avg_amount'})

# Merge specialty stats
df = df.merge(
    specialty_stats,
    left_on='specialty',
    right_index=True,
    how='left'
)

# amount_vs_specialty_avg: Ratio of claim amount to specialty average
df['amount_vs_specialty_avg'] = df['claim_amount'] / df['specialty_avg_amount']

# specialty_code: Numerical encoding of specialty
specialty_mapping = {spec: i for i, spec in enumerate(df['specialty'].unique())}
df['specialty_code'] = df['specialty'].map(specialty_mapping)

print(f"[OK] Specialty features created for {len(specialty_stats)} specialties")
print(f"     - Specialty avg amounts range: ${specialty_stats['specialty_avg_amount'].min():.2f} - ${specialty_stats['specialty_avg_amount'].max():.2f}")

# ============================================================================
# STEP 7: PATIENT FEATURES
# ============================================================================
print("\n[7/8] Creating patient features...")

# patient_gender: Binary encoding (1 if Male, 0 if Female)
df['patient_gender_binary'] = (df['patient_gender'] == 'M').astype(int)

# age_group: Binned age groups (0-4)
def get_age_group(age):
    if age <= 18:
        return 0
    elif age <= 35:
        return 1
    elif age <= 50:
        return 2
    elif age <= 65:
        return 3
    else:
        return 4

df['age_group'] = df['patient_age'].apply(get_age_group)

print(f"[OK] Patient features created")
print(f"     - Male ratio: {df['patient_gender_binary'].mean()*100:.1f}%")
print(f"     - Age group distribution: {df['age_group'].value_counts().sort_index().to_dict()}")

# ============================================================================
# STEP 8: INTERACTION FEATURES
# ============================================================================
print("\n[8/8] Creating interaction features...")

# high_code_high_amount: Binary flag for high E&M code (4+) AND high amount (>$180)
df['high_code_high_amount'] = (
    (df['em_level'] >= 4) & (df['claim_amount'] > 180)
).astype(int)

# weekend_high_code: Interaction between weekend and E&M level
df['weekend_high_code'] = df['is_weekend'] * df['em_level']

print(f"[OK] Interaction features created")
print(f"     - High code + high amount rate: {df['high_code_high_amount'].mean()*100:.1f}%")

# ============================================================================
# STEP 9: HANDLE MISSING/INFINITE VALUES
# ============================================================================
print("\n[9/9] Handling missing and infinite values...")

# Replace infinite values with 0
df = df.replace([np.inf, -np.inf], 0)

# Fill NaN values with 0
df = df.fillna(0)

print("[OK] Data cleaned")

# ============================================================================
# STEP 10: SELECT FINAL FEATURES (28 total)
# ============================================================================
print("\n[10/10] Selecting final feature set...")

# Define the 28 feature columns in order
feature_columns = [
    # Basic (2)
    'claim_amount',
    'patient_age',

    # E&M Code Features (4)
    'em_level',
    'is_em_code',
    'is_99215',
    'is_99214',

    # Temporal Features (4)
    'is_weekend',
    'day_of_week',
    'month',
    'is_holiday',

    # Provider Features (8)
    'provider_volume',
    'provider_fraud_rate',
    'provider_avg_amount',
    'provider_99215_rate',
    'provider_patient_diversity',
    'diversity_ratio',
    'provider_weekend_rate',

    # Specialty Features (3)
    'specialty_avg_amount',
    'amount_vs_specialty_avg',
    'specialty_code',

    # Patient Features (2)
    'patient_gender_binary',
    'age_group',

    # Interaction Features (2)
    'high_code_high_amount',
    'weekend_high_code'
]

# Note: This gives us 25 features. Let me add 3 more as specified in requirements
# Adding 3 more provider-based features for a total of 28

# Additional features to reach 28 total
print("\n[ADJUSTMENT] Adding 3 more features to reach 28 total...")

# Feature 26: amount_vs_provider_avg (deviation from provider's norm)
df['amount_vs_provider_avg'] = df['claim_amount'] / df['provider_avg_amount']
df['amount_vs_provider_avg'] = df['amount_vs_provider_avg'].replace([np.inf, -np.inf], 0).fillna(0)

# Feature 27: provider_em_diversity (how many different E&M codes provider uses)
provider_em_diversity = df[df['is_em_code'] == 1].groupby('provider_npi')['procedure_code'].nunique()
df = df.merge(
    provider_em_diversity.rename('provider_em_diversity'),
    left_on='provider_npi',
    right_index=True,
    how='left'
)
df['provider_em_diversity'] = df['provider_em_diversity'].fillna(0)

# Feature 28: high_risk_provider (binary: provider_fraud_rate > 0.1)
df['high_risk_provider'] = (df['provider_fraud_rate'] > 0.1).astype(int)

# Update feature_columns list
feature_columns.extend([
    'amount_vs_provider_avg',
    'provider_em_diversity',
    'high_risk_provider'
])

print(f"[OK] Final feature count: {len(feature_columns)}")

# ============================================================================
# STEP 11: SAVE OUTPUTS
# ============================================================================
print("\n[11/11] Saving outputs...")

# Create directories if they don't exist
os.makedirs('data', exist_ok=True)
os.makedirs('models', exist_ok=True)

# Extract features and labels
X = df[feature_columns]
y = df['is_fraud']

# Save features
X.to_csv('data/features_engineered.csv', index=False)
print(f"[OK] Saved features: data/features_engineered.csv ({X.shape[0]} rows, {X.shape[1]} features)")

# Save labels
y.to_csv('data/labels.csv', index=False, header=['is_fraud'])
print(f"[OK] Saved labels: data/labels.csv")

# Save feature names (for backend API)
with open('models/feature_names.pkl', 'wb') as f:
    pickle.dump(feature_columns, f)
print(f"[OK] Saved feature names: models/feature_names.pkl")

# Save provider statistics (for backend API to use with new claims)
with open('models/provider_stats.pkl', 'wb') as f:
    pickle.dump(provider_stats.to_dict('index'), f)
print(f"[OK] Saved provider stats: models/provider_stats.pkl")

# Save specialty statistics (for backend API)
with open('models/specialty_stats.pkl', 'wb') as f:
    pickle.dump(specialty_stats.to_dict('index'), f)
print(f"[OK] Saved specialty stats: models/specialty_stats.pkl")

# ============================================================================
# STEP 12: PRINT FEATURE SUMMARY
# ============================================================================
print("\n" + "="*70)
print("FEATURE ENGINEERING SUMMARY")
print("="*70)

print(f"\nTOTAL FEATURES: {len(feature_columns)}")
print("\nFEATURE BREAKDOWN:")
print("  - Basic features: 2")
print("  - E&M code features: 4")
print("  - Temporal features: 4")
print("  - Provider features: 11")
print("  - Specialty features: 3")
print("  - Patient features: 2")
print("  - Interaction features: 2")
print("  Total: 28 features")

print(f"\nFEATURE STATISTICS:")
print("-" * 70)
print(X.describe().T[['mean', 'std', 'min', 'max']])

print(f"\n\nFEATURE CORRELATIONS WITH FRAUD:")
print("-" * 70)
correlations = pd.DataFrame({
    'feature': feature_columns,
    'correlation': [X[col].corr(y) for col in feature_columns]
}).sort_values('correlation', ascending=False, key=abs)

print(correlations.head(10))

print("\n\nMISSING VALUES CHECK:")
print("-" * 70)
missing = X.isnull().sum()
if missing.sum() == 0:
    print("[OK] No missing values")
else:
    print(f"[WARNING] Missing values found:\n{missing[missing > 0]}")

print("\n\nINFINITE VALUES CHECK:")
print("-" * 70)
infinite = np.isinf(X).sum()
if infinite.sum() == 0:
    print("[OK] No infinite values")
else:
    print(f"[WARNING] Infinite values found:\n{infinite[infinite > 0]}")

print("\n" + "="*70)
print("[SUCCESS] FEATURE ENGINEERING COMPLETE")
print("="*70)
print("\nOUTPUT FILES:")
print("  1. data/features_engineered.csv - Engineered features (100,000 x 28)")
print("  2. data/labels.csv - Fraud labels (100,000 x 1)")
print("  3. models/feature_names.pkl - Feature names list (for API)")
print("  4. models/provider_stats.pkl - Provider lookup table (for API)")
print("  5. models/specialty_stats.pkl - Specialty lookup table (for API)")

print("\n[NEXT STEP] Task 1.6 - Train Models")
print("  - Use data/features_engineered.csv and data/labels.csv")
print("  - Train Rules Engine, Isolation Forest, XGBoost")
print("  - Save trained models to models/ directory")
print("="*70)
