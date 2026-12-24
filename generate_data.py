"""
Synthetic Healthcare Billing Claims Dataset Generator
Generates 100,000 claims with realistic fraud patterns for fraud detection ML model
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

print("=" * 70)
print("GENERATING SYNTHETIC HEALTHCARE BILLING CLAIMS DATASET")
print("=" * 70)
print()

# ============================================================================
# CONFIGURATION
# ============================================================================
TOTAL_CLAIMS = 100000
FRAUD_RATE = 0.05
UPCODING_RATIO = 0.60  # 60% of fraud is upcoding
PHANTOM_RATIO = 0.40   # 40% of fraud is phantom billing

NUM_FRAUDULENT = int(TOTAL_CLAIMS * FRAUD_RATE)
NUM_LEGITIMATE = TOTAL_CLAIMS - NUM_FRAUDULENT
NUM_UPCODING = int(NUM_FRAUDULENT * UPCODING_RATIO)
NUM_PHANTOM = NUM_FRAUDULENT - NUM_UPCODING

print(f"Configuration:")
print(f"  Total Claims: {TOTAL_CLAIMS:,}")
print(f"  Legitimate: {NUM_LEGITIMATE:,} ({(1-FRAUD_RATE)*100:.1f}%)")
print(f"  Fraudulent: {NUM_FRAUDULENT:,} ({FRAUD_RATE*100:.1f}%)")
print(f"    - Upcoding: {NUM_UPCODING:,} ({UPCODING_RATIO*100:.0f}%)")
print(f"    - Phantom: {NUM_PHANTOM:,} ({PHANTOM_RATIO*100:.0f}%)")
print()

# ============================================================================
# REFERENCE DATA
# ============================================================================

# Healthcare specialties
SPECIALTIES = [
    'Family Practice',
    'Internal Medicine',
    'Cardiology',
    'Orthopedic Surgery',
    'Pediatrics',
    'Emergency Medicine',
    'Dermatology',
    'Psychiatry'
]

# E&M codes (Evaluation & Management) - Office Visit Codes
EM_CODES = {
    '99212': 110,   # Level 2 - straightforward, 10 min
    '99213': 142,   # Level 3 - low complexity, 15 min
    '99214': 180,   # Level 4 - moderate complexity, 25 min
    '99215': 220    # Level 5 - high complexity, 40 min (HIGHEST)
}

# ICD-10 diagnosis codes (common conditions)
ICD10_CODES = [
    'Z00.00',  # Routine health exam
    'I10',     # Essential hypertension
    'E11.9',   # Type 2 diabetes
    'J06.9',   # Upper respiratory infection
    'M54.5',   # Low back pain
    'R51',     # Headache
    'J20.9',   # Acute bronchitis
    'K21.9',   # GERD
    'F41.9',   # Anxiety disorder
    'E78.5',   # Hyperlipidemia
]

# Base amounts by specialty (average claim amount)
SPECIALTY_BASE_AMOUNTS = {
    'Family Practice': 142,
    'Internal Medicine': 158,
    'Cardiology': 185,
    'Orthopedic Surgery': 210,
    'Pediatrics': 125,
    'Emergency Medicine': 195,
    'Dermatology': 165,
    'Psychiatry': 150
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_npi():
    """Generate a realistic 10-digit NPI number"""
    return str(random.randint(1000000000, 9999999999))

def generate_patient_id():
    """Generate a patient ID"""
    return f"PAT{random.randint(100000, 999999)}"

def generate_date(start_date, end_date, is_weekend=False):
    """Generate a random date, on a weekend or on a weekday"""
    days_between = (end_date - start_date).days

    if is_weekend:
        # Generate weekend dates only (Saturday=5, Sunday=6)
        random_date = None
        while random_date is None or random_date.weekday() not in [5, 6]:
            random_days = random.randint(0, days_between)
            random_date = start_date + timedelta(days=random_days)
        return random_date
    else:
        # Weekday dates only (Monday=0 to Friday=4)
        random_date = None
        while random_date is None or random_date.weekday() in [5, 6]:
            random_days = random.randint(0, days_between)
            random_date = start_date + timedelta(days=random_days)
        return random_date

def add_noise(amount, noise_pct=0.05):
    """Add random noise to amount"""
    noise = np.random.uniform(-noise_pct, noise_pct) * amount
    return round(amount + noise, 2)

# ============================================================================
# PROVIDERS AND THEIR PATIENTS
# ============================================================================
# Every provider submits legitimate claims. Fraudulent providers mix fraud in
# with them, so provider identity or claim volume alone does not reveal the label.

NUM_PROVIDERS = 650
NUM_UPCODING_PROVIDERS = 100
NUM_PHANTOM_PROVIDERS = 50
NORMAL_WEEKEND_RATE = 0.08

used_patient_ids = set()

def generate_patient():
    """Generate a patient whose ID, age and gender stay the same on every claim"""
    patient_id = generate_patient_id()
    while patient_id in used_patient_ids:
        patient_id = generate_patient_id()
    used_patient_ids.add(patient_id)
    age = int(np.clip(np.random.normal(45, 18), 0, 100))
    return patient_id, age, random.choice(['M', 'F'])

def generate_provider(size):
    """Generate a provider; size is its claim volume relative to the average"""
    expected_claims = NUM_LEGITIMATE / NUM_PROVIDERS * size
    num_patients = max(30, int(expected_claims * random.uniform(0.6, 1.5)))
    return {
        'specialty': random.choice(SPECIALTIES),
        'size': size,
        'patients': [generate_patient() for _ in range(num_patients)]
    }

providers = {}
while len(providers) < NUM_PROVIDERS:
    providers[generate_npi()] = generate_provider(np.random.lognormal(0, 0.4))

provider_npis = list(providers)
provider_sizes = [providers[npi]['size'] for npi in provider_npis]

fraud_npis = random.sample(provider_npis, NUM_UPCODING_PROVIDERS + NUM_PHANTOM_PROVIDERS)
upcoding_npis = fraud_npis[:NUM_UPCODING_PROVIDERS]
phantom_npis = fraud_npis[NUM_UPCODING_PROVIDERS:]

# ============================================================================
# GENERATE LEGITIMATE CLAIMS
# ============================================================================

print("Generating legitimate claims...")

legitimate_claims = []
start_date = datetime(2024, 1, 1)
end_date = datetime(2024, 12, 31)

for i in range(NUM_LEGITIMATE):
    # Select provider
    provider_npi = random.choices(provider_npis, weights=provider_sizes)[0]
    provider = providers[provider_npi]
    patient_id, patient_age, patient_gender = random.choice(provider['patients'])

    specialty = provider['specialty']

    # Realistic E&M code distribution for legitimate claims
    # Most claims are 99213 (Level 3), fewer high-level codes
    em_code = np.random.choice(
        list(EM_CODES.keys()),
        p=[0.15, 0.50, 0.25, 0.10]  # Realistic distribution
    )

    # Base amount from E&M code + specialty adjustment
    base_amount = EM_CODES[em_code]
    specialty_factor = SPECIALTY_BASE_AMOUNTS[specialty] / 142  # Normalize to Family Practice
    claim_amount = add_noise(base_amount * specialty_factor, noise_pct=0.10)

    # Mostly weekday services
    is_weekend_service = random.random() < NORMAL_WEEKEND_RATE
    service_date = generate_date(start_date, end_date, is_weekend=is_weekend_service)

    claim = {
        'claim_id': f"CLM{i+1:06d}",
        'provider_npi': provider_npi,
        'specialty': specialty,
        'procedure_code': em_code,
        'diagnosis_code': random.choice(ICD10_CODES),
        'claim_amount': claim_amount,
        'date_of_service': service_date.strftime('%Y-%m-%d'),
        'patient_id': patient_id,
        'patient_age': patient_age,  # Mean 45, SD 18
        'patient_gender': patient_gender,
        'is_fraud': 0,
        'fraud_type': 'legitimate'
    }

    legitimate_claims.append(claim)

print(f"  [OK] Generated {len(legitimate_claims):,} legitimate claims")

# ============================================================================
# GENERATE UPCODING FRAUD CLAIMS
# ============================================================================

print("Generating upcoding fraud claims...")

upcoding_claims = []

for i in range(NUM_UPCODING):
    # Select provider
    provider_npi = random.choice(upcoding_npis)
    provider = providers[provider_npi]
    patient_id, patient_age, patient_gender = random.choice(provider['patients'])

    specialty = provider['specialty']

    # UPCODING PATTERN: Use 99215 excessively (70-80% of the time)
    if random.random() < 0.75:
        em_code = '99215'  # Highest level code
    else:
        em_code = '99214'  # Second highest

    # UPCODING PATTERN: Inflated amounts (10-20% higher than normal)
    base_amount = EM_CODES[em_code]
    specialty_factor = SPECIALTY_BASE_AMOUNTS[specialty] / 142
    inflated_amount = base_amount * specialty_factor * random.uniform(1.10, 1.20)
    claim_amount = add_noise(inflated_amount, noise_pct=0.05)

    # Normal service dates (upcoding is not tied to weekends)
    is_weekend_service = random.random() < NORMAL_WEEKEND_RATE
    service_date = generate_date(start_date, end_date, is_weekend=is_weekend_service)

    claim = {
        'claim_id': f"CLM{NUM_LEGITIMATE + i + 1:06d}",
        'provider_npi': provider_npi,
        'specialty': specialty,
        'procedure_code': em_code,
        'diagnosis_code': random.choice(ICD10_CODES),
        'claim_amount': claim_amount,
        'date_of_service': service_date.strftime('%Y-%m-%d'),
        'patient_id': patient_id,
        'patient_age': patient_age,
        'patient_gender': patient_gender,
        'is_fraud': 1,
        'fraud_type': 'upcoding'
    }

    upcoding_claims.append(claim)

print(f"  [OK] Generated {len(upcoding_claims):,} upcoding fraud claims")

# ============================================================================
# GENERATE PHANTOM BILLING FRAUD CLAIMS
# ============================================================================

print("Generating phantom billing fraud claims...")

phantom_claims = []

for i in range(NUM_PHANTOM):
    # Select provider
    provider_npi = random.choice(phantom_npis)
    provider = providers[provider_npi]

    specialty = provider['specialty']

    # Mixed E&M codes (phantom billing can be any level)
    em_code = random.choice(list(EM_CODES.keys()))

    # Normal amounts (phantom billing is about fake services, not inflated prices)
    base_amount = EM_CODES[em_code]
    specialty_factor = SPECIALTY_BASE_AMOUNTS[specialty] / 142
    claim_amount = add_noise(base_amount * specialty_factor, noise_pct=0.08)

    # PHANTOM PATTERN: More weekend services (30% vs normal 8%)
    is_weekend_service = random.random() < 0.30
    service_date = generate_date(start_date, end_date, is_weekend=is_weekend_service)

    # PHANTOM PATTERN: Low patient diversity (the same few patients billed repeatedly)
    if 'phantom_patients' not in provider:
        provider['phantom_patients'] = random.sample(
            provider['patients'], random.randint(20, 30)
        )
    patient_id, patient_age, patient_gender = random.choice(provider['phantom_patients'])

    claim = {
        'claim_id': f"CLM{NUM_LEGITIMATE + NUM_UPCODING + i + 1:06d}",
        'provider_npi': provider_npi,
        'specialty': specialty,
        'procedure_code': em_code,
        'diagnosis_code': random.choice(ICD10_CODES),
        'claim_amount': claim_amount,
        'date_of_service': service_date.strftime('%Y-%m-%d'),
        'patient_id': patient_id,
        'patient_age': patient_age,
        'patient_gender': patient_gender,
        'is_fraud': 1,
        'fraud_type': 'phantom'
    }

    phantom_claims.append(claim)

print(f"  [OK] Generated {len(phantom_claims):,} phantom billing fraud claims")

# ============================================================================
# COMBINE AND SHUFFLE
# ============================================================================

print()
print("Combining and shuffling all claims...")

all_claims = legitimate_claims + upcoding_claims + phantom_claims
df = pd.DataFrame(all_claims)

# Shuffle to mix legitimate and fraudulent claims
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"  [OK] Total dataset size: {len(df):,} claims")

# ============================================================================
# SAVE TO CSV
# ============================================================================

output_file = 'billing_fraud_claims.csv'
df.to_csv(output_file, index=False)

file_size_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)

print()
print("=" * 70)
print("[OK] DATASET GENERATION COMPLETE")
print("=" * 70)
print()
print(f"[STATS] Dataset Statistics:")
print(f"   Total Claims: {len(df):,}")
print(f"   Legitimate: {len(df[df['is_fraud']==0]):,} ({len(df[df['is_fraud']==0])/len(df)*100:.1f}%)")
print(f"   Fraudulent: {len(df[df['is_fraud']==1]):,} ({len(df[df['is_fraud']==1])/len(df)*100:.1f}%)")
print(f"     - Upcoding: {len(df[df['fraud_type']=='upcoding']):,} ({len(df[df['fraud_type']=='upcoding'])/len(df[df['is_fraud']==1])*100:.0f}% of fraud)")
print(f"     - Phantom: {len(df[df['fraud_type']=='phantom']):,} ({len(df[df['fraud_type']=='phantom'])/len(df[df['is_fraud']==1])*100:.0f}% of fraud)")
print()
print(f"[FILE] Output File: {output_file}")
print(f"   File Size: ~{file_size_mb:.1f} MB")
print(f"   Columns: {len(df.columns)}")
print(f"   Rows: {len(df):,}")
print()
print(f"[OK] Verification:")
print(f"   Missing Values: {df.isnull().sum().sum()}")
print(f"   Duplicate Claims: {df['claim_id'].duplicated().sum()}")
print(f"   Unique Providers: {df['provider_npi'].nunique():,}")
print(f"   Unique Patients: {df['patient_id'].nunique():,}")
print(f"   Date Range: {df['date_of_service'].min()} to {df['date_of_service'].max()}")
print()

# Display fraud patterns validation
print(f"[CHECK] Fraud Pattern Validation:")
print(f"   Upcoding 99215 usage: {len(df[(df['fraud_type']=='upcoding') & (df['procedure_code']=='99215')]) / len(df[df['fraud_type']=='upcoding']) * 100:.1f}%")
print(f"   Legitimate 99215 usage: {len(df[(df['fraud_type']=='legitimate') & (df['procedure_code']=='99215')]) / len(df[df['fraud_type']=='legitimate']) * 100:.1f}%")

weekend_fraud = df[(df['fraud_type']=='phantom') & (pd.to_datetime(df['date_of_service']).dt.dayofweek >= 5)]
print(f"   Phantom weekend billing: {len(weekend_fraud) / len(df[df['fraud_type']=='phantom']) * 100:.1f}%")

weekend_legit = df[(df['fraud_type']=='legitimate') & (pd.to_datetime(df['date_of_service']).dt.dayofweek >= 5)]
print(f"   Legitimate weekend billing: {len(weekend_legit) / len(df[df['fraud_type']=='legitimate']) * 100:.1f}%")

print()
print("=" * 70)
print("[SUCCESS] READY FOR TASK 1.3: EXPLORATORY DATA ANALYSIS")
print("=" * 70)
print()
print("Next step: Run python eda_analysis.py")
