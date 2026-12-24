"""
BillGuard AI - FastAPI Backend
Healthcare Billing Fraud Detection API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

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
# STARTUP EVENT (Will load models later)
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Load ML models on startup
    This will be implemented in Task 2.2
    """
    print("=" * 70)
    print("BILLGUARD AI - BACKEND SERVER STARTING")
    print("=" * 70)
    print()
    print("Status: Backend initialized successfully")
    print("Note: Models will be loaded in Task 2.2")
    print()
    print("=" * 70)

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
        "models_loaded": False,  # Will be True after Task 2.2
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
