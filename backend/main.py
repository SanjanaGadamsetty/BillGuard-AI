"""
BillGuard AI - FastAPI Backend
Healthcare Billing Fraud Detection API
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import List, Optional
from datetime import datetime, timedelta
import time
import uvicorn
import random
import logging
import re
import pickle
import pandas as pd
import numpy as np

# Import feature engineering module
from feature_engineering_api import (
    engineer_features,
    generate_explanation,
    generate_flags
)

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# PYDANTIC MODELS FOR REQUEST/RESPONSE VALIDATION
# ============================================================================

class ClaimData(BaseModel):
    """
    Request model for claim fraud prediction
    Validates all required claim fields with business logic constraints
    """
    claim_id: str = Field(..., description="Unique claim identifier")
    provider_npi: str = Field(..., description="Provider National Provider Identifier")
    specialty: str = Field(..., description="Provider specialty (e.g., 'Family Practice')")
    procedure_code: str = Field(..., description="CPT/E&M code (e.g., '99213')")
    diagnosis_code: str = Field(..., description="ICD-10 diagnosis code")
    claim_amount: float = Field(..., gt=0, description="Claim amount in USD (must be > 0)")
    date_of_service: str = Field(..., description="Service date in YYYY-MM-DD format")
    patient_id: str = Field(..., description="Unique patient identifier")
    patient_age: int = Field(..., ge=0, le=120, description="Patient age (0-120)")
    patient_gender: str = Field(..., description="Patient gender: 'M' or 'F'")

    @field_validator('claim_id', 'provider_npi', 'patient_id')
    @classmethod
    def sanitize_string_fields(cls, v: str) -> str:
        """Sanitize string inputs - remove leading/trailing whitespace and check for SQL injection"""
        v = v.strip()
        # Basic SQL injection check
        dangerous_patterns = ['--', ';', 'DROP', 'DELETE', 'INSERT', 'UPDATE', 'SELECT']
        v_upper = v.upper()
        for pattern in dangerous_patterns:
            if pattern in v_upper:
                raise ValueError(f"Invalid characters detected in input")
        return v

    @field_validator('provider_npi')
    @classmethod
    def validate_npi(cls, v: str) -> str:
        """Validate NPI is exactly 10 digits"""
        v = v.strip()
        if not re.match(r'^\d{10}$', v):
            raise ValueError("Provider NPI must be exactly 10 digits")
        return v

    @field_validator('procedure_code')
    @classmethod
    def validate_procedure_code(cls, v: str) -> str:
        """Validate procedure code is 5 digits"""
        v = v.strip()
        if not re.match(r'^\d{5}$', v):
            raise ValueError("Procedure code must be exactly 5 digits")
        return v

    @field_validator('patient_gender')
    @classmethod
    def validate_gender(cls, v: str) -> str:
        """Validate patient gender is M or F"""
        v = v.strip().upper()
        if v not in ['M', 'F']:
            raise ValueError("patient_gender must be 'M' or 'F'")
        return v

    @field_validator('date_of_service')
    @classmethod
    def validate_date(cls, v: str) -> str:
        """Validate date format, ensure it's valid, and not in the future"""
        try:
            service_date = datetime.strptime(v, '%Y-%m-%d')
        except ValueError:
            raise ValueError("date_of_service must be in YYYY-MM-DD format")

        # Check if date is not in the future
        if service_date > datetime.now():
            raise ValueError("date_of_service cannot be in the future")

        # Check if date is not too far in the past (e.g., > 10 years)
        ten_years_ago = datetime.now() - timedelta(days=3650)
        if service_date < ten_years_ago:
            raise ValueError("date_of_service cannot be more than 10 years in the past")

        return v

    @field_validator('claim_amount')
    @classmethod
    def validate_amount(cls, v: float) -> float:
        """Additional validation for claim amount"""
        if v <= 0:
            raise ValueError("claim_amount must be greater than $0")
        if v > 100000:
            raise ValueError("claim_amount must be less than $100,000")
        return v

    @field_validator('patient_age')
    @classmethod
    def validate_age(cls, v: int) -> int:
        """Validate patient age is within reasonable bounds"""
        if v < 0:
            raise ValueError("patient_age cannot be negative")
        if v > 120:
            raise ValueError("patient_age cannot exceed 120")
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
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(
    title="BillGuard AI API",
    description="Healthcare Billing Fraud Detection API using 3-layer ML approach",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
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
# CUSTOM EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(RequestValidationError)
async def request_validation_handler(request: Request, exc: RequestValidationError):
    """
    Handles FastAPI request body / query param validation errors.
    Returns one entry per failing field in the format the task specifies.
    """
    errors = []
    for error in exc.errors():
        # loc is e.g. ("body", "claim_amount") — take the last segment as the field name
        field = error["loc"][-1] if error["loc"] else "unknown"
        errors.append({
            "detail": error["msg"],
            "field": field,
            "value": error.get("input"),
        })
    logger.error(f"Request validation error: {errors}")
    return JSONResponse(status_code=422, content={"errors": errors})


@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """
    Handles Pydantic ValidationError raised manually in application code.
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(x) for x in error["loc"])
        errors.append({
            "detail": error["msg"],
            "field": field,
            "value": error.get("input"),
        })
    logger.error(f"Validation error: {errors}")
    return JSONResponse(
        status_code=400,
        content={"error": "Validation Error", "errors": errors},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """
    Handles ValueError raised in application code.
    """
    logger.error(f"ValueError: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid Value", "detail": str(exc)},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Catch-all handler for unexpected errors — never leaks internal details.
    """
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred. Please try again later.",
        },
    )

# ============================================================================
# GLOBAL VARIABLES FOR MODELS
# ============================================================================

# Model storage (loaded on startup)
xgb_model = None
isolation_forest = None
feature_names = None
provider_stats = None
specialty_stats = None
models_loaded = False

# In-memory store for recent predictions (resets on server restart)
recent_claims_store = []

# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Load ML models on startup
    """
    global xgb_model, isolation_forest, feature_names, provider_stats, specialty_stats, models_loaded

    logger.info("=" * 70)
    logger.info("BILLGUARD AI - BACKEND SERVER STARTING")
    logger.info("=" * 70)

    try:
        # Load XGBoost model
        with open('../models/xgboost_model.pkl', 'rb') as f:
            xgb_model = pickle.load(f)
        logger.info("[OK] XGBoost model loaded")

        # Load Isolation Forest
        with open('../models/isolation_forest.pkl', 'rb') as f:
            isolation_forest = pickle.load(f)
        logger.info("[OK] Isolation Forest loaded")

        # Load feature names
        with open('../models/feature_names.pkl', 'rb') as f:
            feature_names = pickle.load(f)
        logger.info(f"[OK] Feature names loaded ({len(feature_names)} features)")

        # Load provider statistics
        with open('../models/provider_stats.pkl', 'rb') as f:
            provider_stats = pickle.load(f)
        logger.info(f"[OK] Provider statistics loaded ({len(provider_stats)} providers)")

        # Load specialty statistics
        with open('../models/specialty_stats.pkl', 'rb') as f:
            specialty_stats = pickle.load(f)
        logger.info(f"[OK] Specialty statistics loaded ({len(specialty_stats)} specialties)")

        models_loaded = True

        # Mirror to app.state so endpoints can access models without globals
        app.state.xgb_model = xgb_model
        app.state.isolation_forest = isolation_forest
        app.state.feature_names = feature_names
        app.state.provider_stats = provider_stats
        app.state.specialty_stats = specialty_stats
        app.state.models_loaded = True

        logger.info("[SUCCESS] All models loaded successfully")

    except Exception as e:
        logger.error(f"[ERROR] Failed to load models: {str(e)}")
        logger.warning("API will run but predictions will fail")
        models_loaded = False
        app.state.models_loaded = False

    logger.info("=" * 70)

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
            "predict": "/api/v1/predict",
            "dashboard": "/api/v1/dashboard/stats",
            "models_status": "/api/v1/models/status"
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
        "models_loaded": models_loaded,
        "api_version": "1.0.0"
    }

@app.get("/api/v1/models/status")
def models_status():
    """
    Report load status of every model artifact.
    """
    return {
        "models_loaded": models_loaded,
        "models": {
            "xgboost": "loaded" if xgb_model is not None else "not_loaded",
            "isolation_forest": "loaded" if isolation_forest is not None else "not_loaded",
            "feature_names": "loaded" if feature_names is not None else "not_loaded",
            "provider_stats": "loaded" if provider_stats is not None else "not_loaded",
            "specialty_stats": "loaded" if specialty_stats is not None else "not_loaded",
        },
        "feature_count": len(feature_names) if feature_names is not None else 0,
        "provider_count": len(provider_stats) if provider_stats is not None else 0,
    }

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/api/v1/dashboard/stats")
async def get_dashboard_stats(period: str = "today"):
    """
    Get dashboard statistics for fraud detection

    Args:
        period: Time period for stats ("today", "week", "month")

    Returns:
        Dashboard statistics including fraud counts, savings, and trends

    Note: Currently returns mocked data for hackathon demo.
          Will be connected to real data after model training.
    """
    logger.info(f"Received dashboard stats request for period: {period}")

    try:
        # Validate period parameter
        if period not in ["today", "week", "month"]:
            logger.warning(f"Invalid period requested: {period}")
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid Parameter",
                    "message": "Invalid period. Must be 'today', 'week', or 'month'",
                    "field": "period",
                    "value": period
                }
            )

        # Period multipliers for scaling data
        multipliers = {
            "today": 1,
            "week": 7,
            "month": 30
        }
        multiplier = multipliers[period]

        # Base values (for "today") with slight randomization for realism
        base_total_claims = random.randint(1200, 1300)
        base_fraud_rate = random.uniform(0.043, 0.048)  # 4.3% - 4.8%
        base_fraud_detected = int(base_total_claims * base_fraud_rate)

        # Split fraud into types (60% upcoding, 40% phantom as per data generation)
        upcoding_detected = int(base_fraud_detected * 0.6)
        phantom_detected = base_fraud_detected - upcoding_detected  # Ensure exact sum

        # Calculate savings (assume avg fraud amount * detected cases)
        avg_fraud_amount = random.uniform(230, 240)
        savings = round(avg_fraud_amount * base_fraud_detected, 2)

        # High-risk providers (providers with >10% fraud rate)
        high_risk_providers = random.randint(10, 15)

        # Scale all values by period multiplier
        total_claims = base_total_claims * multiplier
        fraud_detected = base_fraud_detected * multiplier
        upcoding_detected = upcoding_detected * multiplier
        phantom_detected = phantom_detected * multiplier
        savings = round(savings * multiplier, 2)

        # Generate trend data (last 5 days/weeks/months depending on period)
        trends = []
        today = datetime.now()

        if period == "today":
            # Last 5 hours for today
            for i in range(5, 0, -1):
                hour_time = (today - timedelta(hours=i)).strftime("%H:00")
                fraud_count = random.randint(8, 15)
                trends.append({
                    "time": hour_time,
                    "fraud_count": fraud_count
                })
        elif period == "week":
            # Last 7 days for week
            for i in range(6, -1, -1):
                day_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
                fraud_count = random.randint(45, 65)
                trends.append({
                    "date": day_date,
                    "fraud_count": fraud_count
                })
        else:  # month
            # Last 5 weeks for month
            for i in range(4, -1, -1):
                week_date = (today - timedelta(weeks=i)).strftime("%Y-%m-%d")
                fraud_count = random.randint(300, 400)
                trends.append({
                    "week": week_date,
                    "fraud_count": fraud_count
                })

        # Prepare response matching DashboardStats model
        response = {
            "total_claims": total_claims,
            "fraud_detected": fraud_detected,
            "estimated_savings": savings,
            "fraud_rate": round(base_fraud_rate * 100, 2),  # Convert to percentage
            "fraud_by_type": [
                {"type": "Upcoding", "count": upcoding_detected},
                {"type": "Phantom", "count": phantom_detected}
            ],
            # Additional metrics for detailed dashboard
            "high_risk_providers": high_risk_providers,
            "avg_fraud_amount": round(avg_fraud_amount, 2),
            "period": period,
            "trends": trends,
            "last_updated": datetime.now().isoformat()
        }

        logger.info(f"Successfully generated dashboard stats for period: {period}")
        logger.debug(f"Stats summary: {total_claims} claims, {fraud_detected} fraud detected")

        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error generating dashboard stats: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal Server Error",
                "message": "Failed to generate dashboard statistics"
            }
        )


@app.post("/api/v1/predict", response_model=PredictionResponse)
async def predict_fraud(claim: ClaimData):
    """
    Predict fraud for a single claim using the 3-layer ensemble model.

    This endpoint:
    1. Engineers 27 features from the raw claim data
    2. Makes prediction using trained XGBoost model
    3. Determines risk level (HIGH/MEDIUM/LOW)
    4. Generates human-readable explanation
    5. Returns structured prediction response

    Args:
        claim: ClaimData object with all required claim fields

    Returns:
        PredictionResponse with prediction, probability, risk level, flags, and explanation

    Raises:
        HTTPException 503: If models not loaded
        HTTPException 500: If prediction fails
    """
    start_time = time.time()
    logger.info(f"Received prediction request for claim {claim.claim_id}")

    # Check if models are loaded
    if not models_loaded:
        logger.error("Models not loaded - cannot make prediction")
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Service Unavailable",
                "message": "ML models not loaded. Please try again later."
            }
        )

    try:
        # STEP 1: Convert Pydantic model to dict
        raw_claim = claim.dict()
        logger.debug(f"Processing claim: NPI={claim.provider_npi}, "
                    f"Specialty={claim.specialty}, Code={claim.procedure_code}")

        # STEP 2: Engineer features using Person 1's exact pipeline
        features_dict = engineer_features(
            raw_claim,
            provider_stats,
            specialty_stats
        )
        logger.debug(f"Engineered {len(features_dict)} features")

        # STEP 3: Build feature array in the exact order the model expects.
        # Construct the row directly from the dict using feature_names as the
        # key order — avoids creating a full-column DataFrame then reordering it.
        if len(features_dict) != len(feature_names):
            raise ValueError(
                f"Feature count mismatch: expected {len(feature_names)}, "
                f"got {len(features_dict)}"
            )
        X = pd.DataFrame(
            [[features_dict[f] for f in feature_names]],
            columns=feature_names,
        )

        # STEP 4: Make prediction with XGBoost
        prediction_binary = xgb_model.predict(X)[0]
        fraud_probability = float(xgb_model.predict_proba(X)[0, 1])

        logger.info(f"Prediction for {claim.claim_id}: "
                   f"probability={fraud_probability:.4f}, "
                   f"binary={prediction_binary}")

        # STEP 5: Determine risk level
        if fraud_probability >= 0.7:
            risk_level = "HIGH"
        elif fraud_probability >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        # STEP 6: Determine final prediction
        prediction = "FRAUD" if prediction_binary == 1 else "LEGITIMATE"

        # STEP 7: Generate explanation and flags
        explanation = generate_explanation(features_dict, fraud_probability)
        flags = generate_flags(features_dict)

        # STEP 8: Calculate confidence score
        # Simple heuristic: more extreme probabilities = higher confidence
        if fraud_probability > 0.5:
            confidence = min(fraud_probability * 1.2, 1.0)
        else:
            confidence = min((1 - fraud_probability) * 1.2, 1.0)

        # STEP 9: Prepare response
        response = PredictionResponse(
            claim_id=claim.claim_id,
            prediction=prediction,
            risk_level=risk_level,
            fraud_probability=fraud_probability,
            confidence_score=confidence,
            flags=flags,
            explanation=explanation,
            layer_predictions={
                "xgboost": float(fraud_probability),
                "rules_engine": bool(features_dict.get('high_risk_provider', 0) == 1.0),
                "isolation_forest": "N/A"  # Can add if needed
            }
        )

        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            f"Successfully predicted {claim.claim_id}: "
            f"{prediction} ({risk_level} risk) in {duration_ms:.2f}ms"
        )

        recent_claims_store.append({
            "claim_id": claim.claim_id,
            "provider_npi": claim.provider_npi,
            "patient_id": claim.patient_id,
            "procedure_code": claim.procedure_code,
            "claim_amount": float(claim.claim_amount),
            "date_of_service": claim.date_of_service,
            "specialty": claim.specialty,
            "prediction": prediction,
            "risk_level": risk_level,
            "fraud_probability": round(fraud_probability, 4),
            "flags": flags,
            "timestamp": datetime.now().isoformat(),
        })
        if len(recent_claims_store) > 50:
            recent_claims_store.pop(0)

        return response

    except ValueError as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(f"Validation error in prediction after {duration_ms:.2f}ms: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Validation Error",
                "message": str(e)
            }
        )

    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            f"Prediction failed for {claim.claim_id} after {duration_ms:.2f}ms: {str(e)}",
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Prediction Error",
                "message": "Failed to generate fraud prediction. Please check your input data."
            }
        )


# ============================================================================
# CLAIMS & PROVIDERS ENDPOINTS
# ============================================================================

@app.get("/api/v1/claims/recent")
def get_recent_claims(limit: int = 20):
    """Return the most recent predictions (in-memory, resets on restart)."""
    return {"claims": list(reversed(recent_claims_store[-limit:]))}


@app.get("/api/v1/providers")
def get_providers(limit: int = 50):
    """Return top providers by fraud rate from loaded provider_stats."""
    if not models_loaded or provider_stats is None:
        raise HTTPException(503, detail={"message": "Models not loaded"})
    rows = []
    for npi, s in provider_stats.items():
        rows.append({
            "npi": str(npi),
            "volume": int(s.get("provider_volume", 0)),
            "fraud_rate": round(float(s.get("provider_fraud_rate", 0)), 4),
            "avg_amount": round(float(s.get("provider_avg_amount", 0)), 2),
            "rate_99215": round(float(s.get("provider_99215_rate", 0)), 4),
            "weekend_rate": round(float(s.get("provider_weekend_rate", 0)), 4),
        })
    rows.sort(key=lambda x: x["fraud_rate"], reverse=True)
    return {"providers": rows[:limit]}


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
