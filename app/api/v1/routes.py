"""API v1 routes for RiskIntellect."""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import Optional

from app.schemas.upload import UploadRequest, UploadResponse
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse
from app.schemas.analysis import AnalysisResponse
from app.services.upload_service import UploadService
from app.services.analysis_service import AnalysisService


router = APIRouter()
upload_service = UploadService()
analysis_service = AnalysisService()


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_file(
    file: UploadFile = File(..., description="File to upload (CSV, JSON, TXT, PDF)"),
    metadata: Optional[str] = Form(None, description="Optional JSON metadata")
):
    """Upload a file for risk analysis.
    
    Supports:
    - CSV files
    - JSON files
    - Text files (.txt)
    - PDF files
    
    Returns:
        UploadResponse with file ID and metadata
    """
    try:
        import json
        metadata_dict = json.loads(metadata) if metadata else None
        
        response = await upload_service.upload_file(file, metadata_dict)
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/analyze", response_model=AnalyzeResponse, status_code=202)
async def analyze_risk(request: AnalyzeRequest):
    """Initiate risk analysis.
    
    Can analyze:
    - Uploaded file (provide file_id)
    - Direct text input (provide text)
    
    Options:
    - use_llm: Enable LLM-powered analysis
    - include_graph: Build relationship graph
    - calculate_score: Calculate risk severity score
    
    Returns:
        AnalyzeResponse with analysis job ID
    """
    try:
        # Validate request
        if not request.file_id and not request.text:
            raise HTTPException(
                status_code=400,
                detail="Either file_id or text must be provided"
            )
        
        # Create analysis job
        analysis_id = await analysis_service.create_analysis(
            file_id=request.file_id,
            text=request.text,
            options=request.options
        )
        
        return AnalyzeResponse(
            analysis_id=analysis_id,
            status="queued",
            file_id=request.file_id,
            message="Analysis job created successfully"
        )
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str):
    """Get analysis results by ID.
    
    Returns:
        Complete AnalysisResponse with all analysis results
    """
    analysis = analysis_service.get_analysis(analysis_id)
    
    if not analysis:
        raise HTTPException(
            status_code=404,
            detail=f"Analysis {analysis_id} not found"
        )
    
    return analysis
