"""FastAPI application main file."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.routes import router as v1_router
from app.api.v1.forecast_routes import router as forecast_router
from app.api.v1.workflow_routes import router as workflow_router

app = FastAPI(
    title="RiskIntellect API",
    description="Risk Analytics and Intelligence Platform - Backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(v1_router, prefix="/api/v1", tags=["RiskIntellect"])
app.include_router(forecast_router, prefix="/api/v1", tags=["Forecasting"])
app.include_router(workflow_router, prefix="/api/v1", tags=["Workflow"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to RiskIntellect API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload": "POST /api/v1/upload",
            "analyze": "POST /api/v1/analyze",
            "get_analysis": "GET /api/v1/analysis/{id}",
            "workflow": "POST /api/v1/workflow/execute",
            "workflow_json": "POST /api/v1/workflow/execute-json"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "RiskIntellect",
        "version": "1.0.0"
    }
