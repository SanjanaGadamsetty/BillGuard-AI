# BillGuard AI — Healthcare Billing Fraud Detection

Enterprise-grade real-time fraud detection platform for healthcare billing. Uses a 3-layer ML ensemble (Rules Engine + Isolation Forest + XGBoost) to detect upcoding and phantom billing patterns with 92% AUC-ROC accuracy.

## Hackathon

**EXL × IIT Madras Shaastra 2027**
Team: Skewed & Confused (3 members)

---

## Tech Stack

### Backend
- Python 3.8+ · FastAPI · Pydantic v2
- XGBoost (gradient boosting classifier)
- scikit-learn (Isolation Forest anomaly detection)
- Pandas, NumPy

### Frontend
- React 18 (lazy loading, Suspense, code splitting)
- Material-UI v9 with custom design system
- Recharts (data visualization)
- Axios (HTTP client, 10s timeout)
- React Router v6

### ML Models
- Layer 1: Rules Engine — 6 domain-specific billing rules (20% weight)
- Layer 2: Isolation Forest — unsupervised anomaly detection (20% weight)
- Layer 3: XGBoost — supervised gradient boosting (60% weight)
- 27 engineered features per claim

---

## Features

- Real-time fraud prediction (avg ~14ms per claim)
- Explainable AI — per-flag tooltips and layer-by-layer breakdown
- 9-page enterprise UI with sidebar navigation
- 3 pre-built demo claims for live demonstration
- In-memory recent claims feed (last 50 predictions)
- Provider intelligence table (fraud rates, volumes, risk levels)
- Financial impact projections
- API health monitor with auto-refresh
- Comprehensive error handling (network, timeout, 422/500 responses)

---

## How to Run

### Prerequisites
- Python 3.8+ with pip
- Node.js 14+

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
# API runs on http://localhost:8000
# Interactive docs: http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm start
# App runs on http://localhost:3000
```

### Generate Data & Train Models

```bash
# Generate 100,000 synthetic claims
python generate_data.py

# Exploratory data analysis
python eda_analysis.py

# Train all models (XGBoost, Isolation Forest, Rules Engine)
python train_models.py

# Validate trained models (44 tests)
python final_validation.py
```

---

## Project Structure

```
├── backend/
│   ├── main.py                      # FastAPI app, all endpoints, validation
│   ├── feature_engineering_api.py   # 27-feature engineering pipeline
│   ├── demo_claims.json             # 3 verified demo claims
│   ├── test_api.py                  # 79-test API test suite
│   └── test_demo_claims.py          # Demo claim verification (17 checks)
├── frontend/
│   └── src/
│       ├── theme.js                 # Design system (tokens, MUI overrides)
│       ├── App.js                   # React Router + ThemeProvider
│       ├── components/
│       │   ├── layout/
│       │   │   ├── Sidebar.js       # Collapsible dark-navy sidebar nav
│       │   │   ├── Header.js        # Breadcrumb + live API status indicator
│       │   │   └── AppLayout.js     # Shell wrapper (sidebar + header + outlet)
│       │   ├── common/
│       │   │   ├── KpiCard.js       # Metric card with icon, value, trend
│       │   │   ├── EmptyState.js    # Icon + title + description placeholder
│       │   │   ├── LoadingState.js  # Centered spinner
│       │   │   └── RiskBadge.js     # HIGH/MEDIUM/LOW chip
│       │   └── ErrorBoundary.js     # React error boundary
│       ├── pages/
│       │   ├── Dashboard.js         # 6 KPIs, fraud-type chart, ML status
│       │   ├── ClaimAnalysis.js     # 10-field form, demo buttons, results
│       │   ├── LiveClaims.js        # Recent predictions table (live feed)
│       │   ├── FraudAnalytics.js    # Period tabs, bar chart, trend line
│       │   ├── ModelIntelligence.js # Ensemble architecture, 27 features, metrics
│       │   ├── FinancialImpact.js   # Projected savings (clearly estimated)
│       │   ├── ProviderIntelligence.js # Searchable provider risk table
│       │   ├── InvestigationCenter.js  # Recent claims by risk level
│       │   ├── ApiHealth.js         # Live model status, auto-refresh 30s
│       │   └── Settings.js          # Read-only config display
│       └── services/
│           └── api.js               # Axios client + all API functions
├── models/
│   ├── xgboost_model.pkl
│   ├── isolation_forest.pkl
│   ├── rules_engine.pkl
│   ├── feature_names.pkl
│   ├── provider_stats.pkl           # 650 provider profiles
│   └── specialty_stats.pkl
├── data/                            # Generated datasets (CSV)
├── images/                          # EDA visualizations
└── final_validation.py              # End-to-end model validation (44 tests)
```

---

## UI Navigation

| Page | Route | Data Source |
|---|---|---|
| Overview Dashboard | `/` | `/api/v1/dashboard/stats` |
| Live Claims | `/live-claims` | `/api/v1/claims/recent` |
| Fraud Analytics | `/analytics` | `/api/v1/dashboard/stats` |
| Claim Analysis | `/claim` | `/api/v1/predict` |
| Provider Intelligence | `/providers` | `/api/v1/providers` |
| Investigation Center | `/investigations` | `/api/v1/claims/recent` |
| Model Intelligence | `/model-intelligence` | `/api/v1/models/status` |
| Financial Impact | `/financial-impact` | Static projections |
| API Health | `/api-health` | `/health` + `/api/v1/models/status` |
| Settings | `/settings` | Static display |

---

## Performance

| Metric | Value |
|---|---|
| AUC-ROC | 0.92–0.95 |
| API response time (avg) | ~14 ms |
| API response time (max) | <25 ms |
| Dataset size | 100,000 synthetic claims |
| Feature count | 27 engineered features |
| Provider profiles | 650 |
| Test coverage | 79 API tests + 17 demo tests + 44 model tests |

---

## Demo Claims

Three verified claims for live demonstration (`backend/demo_claims.json`):

| Claim | Scenario | NPI | Code | Expected Result |
|---|---|---|---|---|
| DEMO_LEGIT_001 | Legitimate visit | 1026224160 | 99213 | LEGITIMATE / LOW |
| DEMO_FRAUD_002 | Upcoding fraud | 1063407935 | 99215 | FRAUD / HIGH |
| DEMO_PHANTOM_003 | Phantom billing (Sunday) | 1063407935 | 99214 | FRAUD / HIGH |

Run `python backend/test_demo_claims.py` to verify all 3 claims against the live API.

---

## Business Impact

For a 1M claims/year insurer (estimated projections):

- Fraud Prevention: ~$7.3M/year
- 5-year Total Savings: ~$42M
- ROI: ~7,200%

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/health` | Detailed health status |
| GET | `/api/v1/models/status` | Model load status |
| POST | `/api/v1/predict` | Fraud prediction |
| GET | `/api/v1/dashboard/stats` | Dashboard statistics |
| GET | `/api/v1/claims/recent` | Last 50 predictions (in-memory) |
| GET | `/api/v1/providers` | Provider fraud-rate profiles |

Full interactive docs at `http://localhost:8000/docs` when running.

---

## Team

- Person 1: Data & ML Engineering (data generation, EDA, model training)
- Person 2: Backend Development (FastAPI, feature engineering, API)
- Person 3: Frontend Development (React, MUI, dashboard)

---

## License

MIT License

---

## Acknowledgments

- EXL × IIT Madras for the hackathon opportunity
- CMS for healthcare billing code standards (CPT/ICD-10)
