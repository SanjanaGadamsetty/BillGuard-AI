"""
BillGuard AI - FastAPI Backend
Healthcare Billing Fraud Detection API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from typing import Any, Dict, List
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
import pickle
import uvicorn

# ============================================================================
# PYDANTIC MODELS FOR REQUEST/RESPONSE VALIDATION
# ============================================================================

# Specialties the training data covers (keep in sync with generate_data.py)
SPECIALTIES = [
    "Family Practice",
    "Internal Medicine",
    "Cardiology",
    "Orthopedic Surgery",
    "Pediatrics",
    "Emergency Medicine",
    "Dermatology",
    "Psychiatry",
]


class ClaimData(BaseModel):
    """
    Request model for claim fraud prediction
    Validates all required claim fields with business logic constraints
    """
    claim_id: str = Field(..., min_length=1, description="Unique claim identifier")
    provider_npi: str = Field(..., pattern=r"^[0-9]{10}$", description="Provider National Provider Identifier (10 digits)")
    specialty: str = Field(..., description="Provider specialty (e.g., 'Family Practice')")
    procedure_code: str = Field(..., pattern=r"^[0-9]{4}[0-9A-Z]$", description="CPT/E&M code (e.g., '99213')")
    diagnosis_code: str = Field(..., pattern=r"^[A-Z][0-9][0-9A-Z](\.[0-9A-Z]{1,4})?$", description="ICD-10 diagnosis code")
    claim_amount: float = Field(..., gt=0, description="Claim amount in USD (must be > 0)")
    date_of_service: str = Field(..., description="Service date in YYYY-MM-DD format")
    patient_id: str = Field(..., min_length=1, description="Unique patient identifier")
    patient_age: int = Field(..., ge=0, le=120, description="Patient age (0-120)")
    patient_gender: str = Field(..., description="Patient gender: 'M' or 'F'")

    @field_validator('specialty')
    @classmethod
    def validate_specialty(cls, v: str) -> str:
        """Validate specialty is one the models know about"""
        if v not in SPECIALTIES:
            raise ValueError(f"specialty must be one of: {', '.join(SPECIALTIES)}")
        return v

    @field_validator('patient_gender')
    @classmethod
    def validate_gender(cls, v: str) -> str:
        """Validate patient gender is M or F"""
        if v not in ['M', 'F']:
            raise ValueError("patient_gender must be 'M' or 'F'")
        return v

    @field_validator('date_of_service')
    @classmethod
    def validate_date(cls, v: str) -> str:
        """Validate date format and ensure it's a valid date"""
        try:
            service_date = datetime.strptime(v, '%Y-%m-%d')
        except ValueError:
            raise ValueError("date_of_service must be in YYYY-MM-DD format")
        if service_date > datetime.now():
            raise ValueError("date_of_service cannot be in the future")
        return v

    @field_validator('claim_amount')
    @classmethod
    def validate_amount(cls, v: float) -> float:
        """Additional validation for claim amount"""
        if v <= 0:
            raise ValueError("claim_amount must be greater than 0")
        if v > 100000:  # Sanity check for extremely high amounts
            raise ValueError("claim_amount exceeds reasonable limit ($100,000)")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "claim_id": "CLM123456",
                "provider_npi": "1234567890",
                "specialty": "Family Practice",
                "procedure_code": "99213",
                "diagnosis_code": "E11.9",
                "claim_amount": 185.50,
                "date_of_service": "2024-12-24",
                "patient_id": "PAT987654",
                "patient_age": 45,
                "patient_gender": "M"
            }
        }


class PredictionResponse(BaseModel):
    """
    Response model for fraud prediction
    Contains prediction result, confidence, and explanation
    """
    claim_id: str = Field(..., description="Claim ID from request")
    prediction: str = Field(..., description="FRAUD or LEGITIMATE")
    risk_level: str = Field(..., description="HIGH, MEDIUM, or LOW")
    fraud_probability: float = Field(..., ge=0.0, le=1.0, description="Fraud probability (0.0-1.0)")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Model confidence (0.0-1.0)")
    flags: List[str] = Field(default_factory=list, description="Risk flags detected")
    explanation: List[str] = Field(default_factory=list, description="Human-readable explanation")
    layer_predictions: dict = Field(
        default_factory=dict,
        description="Individual predictions from each model layer"
    )

    @field_validator('prediction')
    @classmethod
    def validate_prediction(cls, v: str) -> str:
        """Validate prediction value"""
        if v not in ['FRAUD', 'LEGITIMATE']:
            raise ValueError("prediction must be 'FRAUD' or 'LEGITIMATE'")
        return v

    @field_validator('risk_level')
    @classmethod
    def validate_risk_level(cls, v: str) -> str:
        """Validate risk level"""
        if v not in ['HIGH', 'MEDIUM', 'LOW']:
            raise ValueError("risk_level must be 'HIGH', 'MEDIUM', or 'LOW'")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "claim_id": "CLM123456",
                "prediction": "FRAUD",
                "risk_level": "HIGH",
                "fraud_probability": 0.87,
                "confidence_score": 0.92,
                "flags": [
                    "HIGH_EM_CODE",
                    "WEEKEND_SERVICE",
                    "AMOUNT_DEVIATION"
                ],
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
        }


class DashboardStats(BaseModel):
    """
    Response model for dashboard statistics
    """
    total_claims: int = Field(..., description="Total claims processed")
    fraud_detected: int = Field(..., description="Number of fraudulent claims")
    estimated_savings: float = Field(..., description="Estimated savings in USD")
    fraud_rate: float = Field(..., description="Fraud rate percentage")
    fraud_by_type: List[dict] = Field(
        default_factory=list,
        description="Fraud breakdown by type"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "total_claims": 1247,
                "fraud_detected": 56,
                "estimated_savings": 423456.00,
                "fraud_rate": 4.5,
                "fraud_by_type": [
                    {"type": "Upcoding", "count": 34},
                    {"type": "Phantom", "count": 22}
                ]
            }
        }


# ============================================================================
# MODEL LOADING
# ============================================================================

# backend/models is a local link to ../models and is not in git, so fall back
# to the real folder on machines where the link has not been created.
BACKEND_DIR = Path(__file__).resolve().parent
MODELS_DIR = BACKEND_DIR / "models"
if not MODELS_DIR.is_dir():
    MODELS_DIR = BACKEND_DIR.parent / "models"

# Every models/*.pkl file, keyed by file name without the extension,
# e.g. artifacts["provider_stats"]
artifacts: Dict[str, Any] = {}


def load_artifacts() -> None:
    """Load every pickle in MODELS_DIR. Unpickling runs code: trusted files only."""
    artifacts.clear()
    for path in sorted(MODELS_DIR.glob("*.pkl")):
        try:
            with open(path, "rb") as f:
                artifacts[path.stem] = pickle.load(f)
            print(f"[OK] Loaded {path.name}")
        except Exception as e:
            print(f"[FAIL] Could not load {path.name}: {e}")


def has_trained_model() -> bool:
    """True if any loaded artifact can make predictions (not just lookup tables)."""
    return any(hasattr(obj, "predict") for obj in artifacts.values())


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load pickles before the server starts accepting requests."""
    load_artifacts()
    yield


# ============================================================================
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(
    title="BillGuard AI API",
    description="Healthcare Billing Fraud Detection API using 3-layer ML approach",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# ============================================================================
# CORS MIDDLEWARE (Allow frontend to access API)
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development - allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/")
def root():
    """
    Health check endpoint
    Returns API status and version
    """
    return {
        "status": "online",
        "service": "BillGuard AI",
        "version": "1.0.0",
        "message": "Healthcare Billing Fraud Detection API",
        "docs": "/docs",
        "endpoints": {
            "health": "/",
            "predict": "/api/v1/predict (coming in Task 2.6)",
            "dashboard": "/api/v1/dashboard/stats (coming in Task 2.7)",
            "provider": "/api/v1/providers/{npi}/profile (coming in Task 2.8)"
        }
    }

@app.get("/health")
def health_check():
    """
    Detailed health check
    """
    return {
        "status": "healthy",
        "backend": "running",
        "models_loaded": has_trained_model(),
        "artifacts": sorted(artifacts),
        "api_version": "1.0.0"
    }

# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    print("Starting BillGuard AI Backend Server...")
    print("Server will run on: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print()

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
