"""
Exploratory Data Analysis for Healthcare Billing Fraud Detection
Generates 5 comprehensive visualization sets to understand fraud patterns
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

print("=" * 70)
print("EXPLORATORY DATA ANALYSIS - BILLING FRAUD DETECTION")
print("=" * 70)
print()

# ============================================================================
# LOAD DATA
# ============================================================================

print("[1/6] Loading data...")
df = pd.read_csv('billing_fraud_claims.csv')
print(f"[OK] Loaded {len(df):,} claims")
print(f"      Fraud rate: {df['is_fraud'].mean()*100:.2f}%")
print()

# ============================================================================
# VISUALIZATION 1: FRAUD DISTRIBUTION ANALYSIS
# ============================================================================

print("[2/6] Creating Fraud Distribution visualizations...")

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# 1a. Overall Fraud Rate (Pie Chart)
fraud_counts = df['is_fraud'].value_counts()
axes[0].pie(fraud_counts, labels=['Legitimate', 'Fraudulent'],
            autopct='%1.1f%%', colors=['#4CAF50', '#F44336'],
            startangle=90, explode=(0, 0.1))
axes[0].set_title('Overall Fraud Rate', fontsize=14, fontweight='bold')

# 1b. Fraud Type Distribution (Bar Chart)
fraud_type_counts = df[df['is_fraud']==1]['fraud_type'].value_counts()
bars = axes[1].bar(fraud_type_counts.index, fraud_type_counts.values,
            color=['#FF9800', '#9C27B0'])
axes[1].set_title('Fraud Types', fontsize=14, fontweight='bold')
axes[1].set_ylabel('Count')
axes[1].set_xlabel('Fraud Type')
# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}',
                ha='center', va='bottom')

# 1c. Fraud Rate by Specialty (Horizontal Bar)
fraud_by_specialty = df.groupby('specialty')['is_fraud'].agg(['sum', 'count'])
fraud_by_specialty['rate'] = fraud_by_specialty['sum'] / fraud_by_specialty['count']
fraud_by_specialty = fraud_by_specialty.sort_values('rate')
bars = axes[2].barh(fraud_by_specialty.index, fraud_by_specialty['rate'], color='#2196F3')
axes[2].set_title('Fraud Rate by Specialty', fontsize=14, fontweight='bold')
axes[2].set_xlabel('Fraud Rate')
# Add percentage labels
for i, (idx, row) in enumerate(fraud_by_specialty.iterrows()):
    axes[2].text(row['rate'], i, f" {row['rate']*100:.1f}%", va='center')

plt.tight_layout()
plt.savefig('images/01_fraud_distribution.png', dpi=300, bbox_inches='tight')
print("   [OK] Saved: images/01_fraud_distribution.png")

print(f"\n   [INSIGHTS]")
print(f"   - Total fraud rate: {fraud_counts[1]/len(df)*100:.2f}%")
print(f"   - Upcoding cases: {sum(df['fraud_type']=='upcoding'):,} ({sum(df['fraud_type']=='upcoding')/fraud_counts[1]*100:.0f}% of fraud)")
print(f"   - Phantom cases: {sum(df['fraud_type']=='phantom'):,} ({sum(df['fraud_type']=='phantom')/fraud_counts[1]*100:.0f}% of fraud)")
print(f"   - Highest fraud rate specialty: {fraud_by_specialty.iloc[-1].name} ({fraud_by_specialty.iloc[-1]['rate']*100:.1f}%)")
print()

plt.close()

# ============================================================================
# VISUALIZATION 2: E&M CODE ANALYSIS (UPCODING SIGNAL)
# ============================================================================

print("[3/6] Creating E&M Code Analysis visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 2a. E&M Code Distribution: Fraud vs Legitimate
em_codes = [99212, 99213, 99214, 99215]
em_code_labels = ['99212', '99213', '99214', '99215']
legit_em = df[df['is_fraud']==0]['procedure_code'].value_counts().reindex(em_codes, fill_value=0)
fraud_em = df[df['is_fraud']==1]['procedure_code'].value_counts().reindex(em_codes, fill_value=0)

x = np.arange(len(em_codes))
width = 0.35

bars1 = axes[0,0].bar(x - width/2, legit_em, width, label='Legitimate', color='#4CAF50')
bars2 = axes[0,0].bar(x + width/2, fraud_em, width, label='Fraudulent', color='#F44336')
axes[0,0].set_xlabel('E&M Code')
axes[0,0].set_ylabel('Count')
axes[0,0].set_title('E&M Code Distribution: Fraud vs Legitimate',
                    fontsize=12, fontweight='bold')
axes[0,0].set_xticks(x)
axes[0,0].set_xticklabels(em_code_labels)
axes[0,0].legend()

# 2b. Upcoding Claims: Code Distribution (Pie)
upcoding_em = df[df['fraud_type']=='upcoding']['procedure_code'].value_counts()
axes[0,1].pie(upcoding_em, labels=upcoding_em.index, autopct='%1.1f%%', startangle=90)
axes[0,1].set_title('Upcoding Claims: Code Distribution',
                    fontsize=12, fontweight='bold')

# 2c. Provider 99215 Usage Rate vs Fraud Rate (Scatter)
provider_stats = []
for provider in df['provider_npi'].unique():
    provider_claims = df[df['provider_npi'] == provider]
    if len(provider_claims) >= 10:  # Min 10 claims for reliability
        em_99215_rate = sum(provider_claims['procedure_code'] == 99215) / len(provider_claims)
        fraud_rate = provider_claims['is_fraud'].mean()
        provider_stats.append({'99215_rate': em_99215_rate, 'fraud_rate': fraud_rate})

provider_df = pd.DataFrame(provider_stats)
scatter = axes[1,0].scatter(provider_df['99215_rate'], provider_df['fraud_rate'],
                 alpha=0.6, s=50, c=provider_df['fraud_rate'], cmap='Reds')
axes[1,0].set_xlabel('Provider 99215 Usage Rate')
axes[1,0].set_ylabel('Provider Fraud Rate')
axes[1,0].set_title('99215 Usage vs Fraud Rate (Provider-Level)',
                    fontsize=12, fontweight='bold')
axes[1,0].axvline(x=0.15, color='green', linestyle='--', label='Normal (15%)', alpha=0.7)
axes[1,0].axvline(x=0.5, color='red', linestyle='--', label='Suspicious (50%)', alpha=0.7)
axes[1,0].legend()
plt.colorbar(scatter, ax=axes[1,0], label='Fraud Rate')

# 2d. E&M Level Distribution (Stacked Bar)
em_level_fraud = df.groupby(['procedure_code', 'is_fraud']).size().unstack(fill_value=0)
em_level_fraud = em_level_fraud.reindex(em_codes, fill_value=0)
em_level_fraud.plot(kind='bar', stacked=True, ax=axes[1,1],
                   color=['#4CAF50', '#F44336'], width=0.7)
axes[1,1].set_title('E&M Codes: Stacked by Fraud Status',
                    fontsize=12, fontweight='bold')
axes[1,1].set_xlabel('E&M Code')
axes[1,1].set_ylabel('Count')
axes[1,1].legend(['Legitimate', 'Fraudulent'])
axes[1,1].set_xticklabels(em_code_labels, rotation=0)

plt.tight_layout()
plt.savefig('images/02_em_code_analysis.png', dpi=300, bbox_inches='tight')
print("   [OK] Saved: images/02_em_code_analysis.png")

print(f"\n   [INSIGHTS - UPCODING SIGNAL]")
legit_99215_pct = legit_em[99215]/legit_em.sum()*100
fraud_99215_pct = fraud_em[99215]/fraud_em.sum()*100
print(f"   - Legitimate claims: 99213 most common ({legit_em[99213]/legit_em.sum()*100:.1f}%)")
print(f"   - Fraudulent claims: 99215 most common ({fraud_99215_pct:.1f}%)")
print(f"   - UPCODING SIGNAL: Fraudsters use 99215 {fraud_99215_pct/legit_99215_pct:.1f}x more often")
high_99215 = provider_df[provider_df['99215_rate'] > 0.2]['fraud_rate'].mean()
print(f"   - Providers with >20% usage of 99215 avg fraud rate: {high_99215*100:.1f}%")
print()

plt.close()

# ============================================================================
# VISUALIZATION 3: CLAIM AMOUNT ANALYSIS
# ============================================================================

print("[4/6] Creating Claim Amount Analysis visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 3a. Amount Distribution: Overlapping Histograms
axes[0,0].hist(df[df['is_fraud']==0]['claim_amount'], bins=50,
               alpha=0.7, label='Legitimate', color='#4CAF50', edgecolor='black')
axes[0,0].hist(df[df['is_fraud']==1]['claim_amount'], bins=50,
               alpha=0.7, label='Fraudulent', color='#F44336', edgecolor='black')
axes[0,0].set_xlabel('Claim Amount ($)')
axes[0,0].set_ylabel('Frequency')
axes[0,0].set_title('Claim Amount Distribution', fontsize=12, fontweight='bold')
axes[0,0].legend()
axes[0,0].axvline(x=200, color='red', linestyle='--', alpha=0.5, label='$200 threshold')

# 3b. Boxplot by Fraud Status
df_boxplot = df.copy()
df_boxplot['fraud_label'] = df_boxplot['is_fraud'].map({0: 'Legitimate', 1: 'Fraudulent'})
df_boxplot.boxplot(column='claim_amount', by='fraud_label', ax=axes[0,1])
axes[0,1].set_xlabel('Claim Type')
axes[0,1].set_ylabel('Claim Amount ($)')
axes[0,1].set_title('Claim Amount: Fraud vs Legitimate', fontsize=12, fontweight='bold')
plt.sca(axes[0,1])
plt.xticks([1, 2], ['Legitimate', 'Fraudulent'])

# 3c. Violin Plot: Amount by E&M Code
# Create data for each E&M code
em_amounts = []
plot_labels = []
for i, code in enumerate(em_codes):
    amounts = df[df['procedure_code']==code]['claim_amount'].values
    if len(amounts) > 0:
        em_amounts.append(amounts)
        plot_labels.append(em_code_labels[i])

if len(em_amounts) > 0:
    parts = axes[1,0].violinplot(em_amounts, positions=range(len(em_amounts)),
                                 showmeans=True, showmedians=True)
    axes[1,0].set_xlabel('E&M Code')
    axes[1,0].set_ylabel('Claim Amount ($)')
    axes[1,0].set_title('Amount Distribution by E&M Code', fontsize=12, fontweight='bold')
    axes[1,0].set_xticks(range(len(plot_labels)))
    axes[1,0].set_xticklabels(plot_labels)

# 3d. Scatter: Amount vs Fraud (with jitter)
sample_df = df.sample(n=min(2000, len(df)), random_state=42)
colors = ['#F44336' if x == 1 else '#4CAF50' for x in sample_df['is_fraud']]
jitter = np.random.normal(0.5, 0.08, len(sample_df))
axes[1,1].scatter(sample_df['claim_amount'], jitter,
                 c=colors, alpha=0.4, s=20)
axes[1,1].set_xlabel('Claim Amount ($)')
axes[1,1].set_ylabel('Fraud Status (Jittered)')
axes[1,1].set_title('Claim Amount vs Fraud Status', fontsize=12, fontweight='bold')
axes[1,1].axvline(x=200, color='orange', linestyle='--', label='$200 threshold', alpha=0.7)
axes[1,1].set_yticks([0, 1])
axes[1,1].set_yticklabels(['Legitimate', 'Fraudulent'])
axes[1,1].legend()

plt.tight_layout()
plt.savefig('images/03_amount_analysis.png', dpi=300, bbox_inches='tight')
print("   [OK] Saved: images/03_amount_analysis.png")

print(f"\n   [INSIGHTS - AMOUNT SIGNAL]")
legit_avg = df[df['is_fraud']==0]['claim_amount'].mean()
fraud_avg = df[df['is_fraud']==1]['claim_amount'].mean()
print(f"   - Legitimate avg: ${legit_avg:.2f}")
print(f"   - Fraudulent avg: ${fraud_avg:.2f}")
print(f"   - Fraud claims are {fraud_avg/legit_avg:.2f}x higher on average")
print(f"   - AMOUNT SIGNAL: Higher amounts correlate with fraud")
print()

plt.close()

# ============================================================================
# VISUALIZATION 4: VOLUME & TEMPORAL ANALYSIS (PHANTOM BILLING)
# ============================================================================

print("[5/6] Creating Volume & Temporal Analysis visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 4a. Claims Per Provider (Histogram)
claims_per_provider = df.groupby('provider_npi').size()
axes[0,0].hist(claims_per_provider, bins=50, edgecolor='black', color='#2196F3')
axes[0,0].set_xlabel('Claims Per Provider')
axes[0,0].set_ylabel('Number of Providers')
axes[0,0].set_title('Provider Claim Volume Distribution', fontsize=12, fontweight='bold')
axes[0,0].axvline(x=claims_per_provider.median(), color='red',
                 linestyle='--', label=f'Median: {claims_per_provider.median():.0f}')
axes[0,0].legend()

# 4b. High-Volume Providers: Volume vs Fraud Rate (Scatter)
high_volume_providers = claims_per_provider[claims_per_provider > claims_per_provider.quantile(0.75)].index
volume_fraud_rates = []
for provider in high_volume_providers:
    provider_data = df[df['provider_npi'] == provider]
    volume_fraud_rates.append({
        'volume': len(provider_data),
        'fraud_rate': provider_data['is_fraud'].mean()
    })

volume_fraud_df = pd.DataFrame(volume_fraud_rates)
scatter = axes[0,1].scatter(volume_fraud_df['volume'], volume_fraud_df['fraud_rate'],
                 alpha=0.6, s=50, c=volume_fraud_df['fraud_rate'], cmap='Reds')
axes[0,1].set_xlabel('Provider Claim Volume')
axes[0,1].set_ylabel('Fraud Rate')
axes[0,1].set_title('High-Volume Providers: Volume vs Fraud Rate', fontsize=12, fontweight='bold')
axes[0,1].axhline(y=0.05, color='green', linestyle='--', label='Normal (5%)', alpha=0.7)
axes[0,1].legend()
plt.colorbar(scatter, ax=axes[0,1], label='Fraud Rate')

# 4c. Weekend vs Weekday Billing (Grouped Bar)
df['date_of_service'] = pd.to_datetime(df['date_of_service'])
df['is_weekend'] = df['date_of_service'].dt.dayofweek >= 5

weekend_fraud = df.groupby(['is_weekend', 'is_fraud']).size().unstack(fill_value=0)
weekend_fraud_pct = weekend_fraud.div(weekend_fraud.sum(axis=1), axis=0) * 100

x = np.arange(2)
width = 0.35
bars1 = axes[1,0].bar(x - width/2, weekend_fraud_pct[0], width, label='Legitimate', color='#4CAF50')
bars2 = axes[1,0].bar(x + width/2, weekend_fraud_pct[1], width, label='Fraudulent', color='#F44336')
axes[1,0].set_xlabel('Service Day Type')
axes[1,0].set_ylabel('Percentage')
axes[1,0].set_title('Weekend vs Weekday Billing: Fraud Distribution', fontsize=12, fontweight='bold')
axes[1,0].set_xticks(x)
axes[1,0].set_xticklabels(['Weekday', 'Weekend'])
axes[1,0].legend()

# 4d. Claims Over Time (Weekly Line Chart)
df_sorted = df.sort_values('date_of_service')
df_sorted['week'] = df_sorted['date_of_service'].dt.to_period('W')
weekly_claims = df_sorted.groupby(['week', 'is_fraud']).size().unstack(fill_value=0)

weekly_claims.plot(ax=axes[1,1], color=['#4CAF50', '#F44336'], linewidth=2, marker='o', markersize=4)
axes[1,1].set_xlabel('Week')
axes[1,1].set_ylabel('Number of Claims')
axes[1,1].set_title('Claims Over Time (Weekly)', fontsize=12, fontweight='bold')
axes[1,1].legend(['Legitimate', 'Fraudulent'])
axes[1,1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig('images/04_volume_temporal.png', dpi=300, bbox_inches='tight')
print("   [OK] Saved: images/04_volume_temporal.png")

print(f"\n   [INSIGHTS - PHANTOM BILLING SIGNAL]")
weekend_fraud_rate = df[df['is_weekend']]['is_fraud'].mean()
weekday_fraud_rate = df[~df['is_weekend']]['is_fraud'].mean()
print(f"   - Weekday fraud rate: {weekday_fraud_rate*100:.2f}%")
print(f"   - Weekend fraud rate: {weekend_fraud_rate*100:.2f}%")
print(f"   - PHANTOM SIGNAL: Weekend billing {weekend_fraud_rate/weekday_fraud_rate:.1f}x higher fraud rate")
high_vol_fraud = volume_fraud_df['fraud_rate'].mean()
print(f"   - High-volume providers avg fraud rate: {high_vol_fraud*100:.1f}%")
print(f"   - Overall fraud rate, for comparison: {df['is_fraud'].mean()*100:.1f}%")
print()

plt.close()

# ============================================================================
# VISUALIZATION 5: FEATURE CORRELATION HEATMAP
# ============================================================================

print("[6/6] Creating Feature Correlation Heatmap...")

# Create numerical features for correlation
df_corr = df.copy()
df_corr['em_level'] = df_corr['procedure_code'].map({
    99212: 2, 99213: 3, 99214: 4, 99215: 5
}).fillna(0)
df_corr['is_weekend'] = df_corr['is_weekend'].astype(int)

# Select features for correlation analysis
correlation_features = ['claim_amount', 'patient_age', 'em_level',
                       'is_weekend', 'is_fraud']

# Calculate correlation matrix
corr_matrix = df_corr[correlation_features].corr()

# Plot heatmap
plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdYlGn_r',
            center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
            vmin=-1, vmax=1)
plt.title('Feature Correlation with Fraud', fontsize=14, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('images/05_correlation_heatmap.png', dpi=300, bbox_inches='tight')
print("   [OK] Saved: images/05_correlation_heatmap.png")

print(f"\n   [INSIGHTS - FEATURE CORRELATIONS]")
fraud_corr = corr_matrix['is_fraud'].sort_values(ascending=False)
print("   Key Correlations with Fraud:")
for feature, corr in fraud_corr.items():
    if feature != 'is_fraud':
        direction = "positive" if corr > 0 else "negative"
        strength = "strong" if abs(corr) > 0.3 else "moderate" if abs(corr) > 0.15 else "weak"
        print(f"   - {feature:20s}: {corr:+.3f} ({strength} {direction})")
print()

plt.close()

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================

def print_summary_statistics(df):
    """Print comprehensive summary statistics"""
    print("\n" + "=" * 70)
    print("EXPLORATORY DATA ANALYSIS SUMMARY")
    print("=" * 70)

    print(f"\n[STATS] DATASET OVERVIEW:")
    print(f"   Total Claims: {len(df):,}")
    print(f"   Legitimate: {sum(df['is_fraud']==0):,} ({sum(df['is_fraud']==0)/len(df)*100:.1f}%)")
    print(f"   Fraudulent: {sum(df['is_fraud']==1):,} ({sum(df['is_fraud']==1)/len(df)*100:.1f}%)")
    print(f"   - Upcoding: {sum(df['fraud_type']=='upcoding'):,}")
    print(f"   - Phantom: {sum(df['fraud_type']=='phantom'):,}")

    print(f"\n[STATS] CLAIM AMOUNTS:")
    print(f"   Legitimate - Mean: ${df[df['is_fraud']==0]['claim_amount'].mean():.2f}")
    print(f"   Legitimate - Median: ${df[df['is_fraud']==0]['claim_amount'].median():.2f}")
    print(f"   Fraudulent - Mean: ${df[df['is_fraud']==1]['claim_amount'].mean():.2f}")
    print(f"   Fraudulent - Median: ${df[df['is_fraud']==1]['claim_amount'].median():.2f}")

    print(f"\n[STATS] PROVIDER STATISTICS:")
    print(f"   Unique Providers: {df['provider_npi'].nunique():,}")
    print(f"   Avg Claims per Provider: {len(df)/df['provider_npi'].nunique():.1f}")
    print(f"   Max Claims (single provider): {df['provider_npi'].value_counts().max()}")

    print(f"\n[STATS] PATIENT STATISTICS:")
    print(f"   Unique Patients: {df['patient_id'].nunique():,}")
    print(f"   Avg Age: {df['patient_age'].mean():.1f} years")
    print(f"   Gender Split: {sum(df['patient_gender']=='M')/len(df)*100:.1f}% M, {sum(df['patient_gender']=='F')/len(df)*100:.1f}% F")

    print(f"\n[STATS] E&M CODE DISTRIBUTION:")
    for code in [99212, 99213, 99214, 99215]:
        legit_pct = sum((df['procedure_code']==code) & (df['is_fraud']==0)) / sum(df['is_fraud']==0) * 100
        fraud_pct = sum((df['procedure_code']==code) & (df['is_fraud']==1)) / sum(df['is_fraud']==1) * 100
        print(f"   {code}: Legit {legit_pct:5.1f}% | Fraud {fraud_pct:5.1f}%")

    print(f"\n[STATS] TEMPORAL PATTERNS:")
    weekend_fraud_rate = df[df['is_weekend']]['is_fraud'].mean() * 100
    weekday_fraud_rate = df[~df['is_weekend']]['is_fraud'].mean() * 100
    print(f"   Weekday Fraud Rate: {weekday_fraud_rate:.2f}%")
    print(f"   Weekend Fraud Rate: {weekend_fraud_rate:.2f}%")
    print(f"   Weekend Risk: {weekend_fraud_rate/weekday_fraud_rate:.1f}x higher")

    print(f"\n[STATS] DATA QUALITY CHECKS:")
    print(f"   Missing Values: {df.isnull().sum().sum()}")
    print(f"   Duplicate Claims: {df['claim_id'].duplicated().sum()}")
    print(f"   Invalid Amounts: {sum(df['claim_amount'] <= 0)}")

    print("\n" + "=" * 70)
    print("[SUCCESS] EDA COMPLETE - Ready for Feature Engineering & Modeling")
    print("=" * 70)
    print()
    print("Generated visualizations:")
    print("   [1] images/01_fraud_distribution.png")
    print("   [2] images/02_em_code_analysis.png")
    print("   [3] images/03_amount_analysis.png")
    print("   [4] images/04_volume_temporal.png")
    print("   [5] images/05_correlation_heatmap.png")
    print()

print_summary_statistics(df)

print("=" * 70)
print("Next step: Task 1.4 - Document EDA Insights")
print("=" * 70)
