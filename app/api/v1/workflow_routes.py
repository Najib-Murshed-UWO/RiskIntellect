"""Workflow routes for complete RiskIntellect pipeline."""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
import json

from app.services.workflow_service import WorkflowService
from app.schemas.analyze import AnalyzeRequest


router = APIRouter()
workflow_service = WorkflowService()


@router.post("/workflow/execute")
async def execute_workflow(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None),
    options: Optional[str] = Form(None)
):
    """
    Execute complete RiskIntellect workflow:
    upload → extract → score → graph → forecast → pdf → response
    
    Args:
        file: Optional file upload (CSV, JSON, TXT)
        text: Optional direct text input
        metadata: Optional JSON metadata string
        options: Optional JSON options string:
            - include_graph: Build knowledge graph (default: True)
            - include_forecast: Generate forecasts (default: True)
            - include_pdf: Generate PDF report (default: True)
            - forecast_periods: Number of days to forecast (default: 30)
    
    Returns:
        Complete workflow response with all results
    """
    try:
        # Parse metadata and options
        metadata_dict = json.loads(metadata) if metadata else None
        options_dict = json.loads(options) if options else None
        
        # Handle file upload if provided
        file_id = None
        if file:
            from app.services.upload_service import UploadService
            upload_service = UploadService()
            upload_response = await upload_service.upload_file(file, metadata_dict)
            file_id = upload_response.file_id
        
        # Execute workflow
        result = await workflow_service.execute_full_workflow(
            file_id=file_id,
            text=text,
            metadata=metadata_dict,
            options=options_dict
        )
        
        return JSONResponse(content=result, status_code=200)
    
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON in metadata or options: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")


@router.post("/workflow/execute-json")
async def execute_workflow_json(request: dict):
    """
    Execute workflow with JSON request body.
    
    Request body:
    {
        "file_id": "optional_file_id",
        "text": "optional_text_input",
        "metadata": {...},
        "options": {
            "include_graph": true,
            "include_forecast": true,
            "include_pdf": true,
            "forecast_periods": 30
        }
    }
    """
    try:
        result = await workflow_service.execute_full_workflow(
            file_id=request.get("file_id"),
            text=request.get("text"),
            metadata=request.get("metadata"),
            options=request.get("options")
        )
        
        return JSONResponse(content=result, status_code=200)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Workflow execution failed: {str(e)}")


@router.get("/workflow/{workflow_id}/pdf")
async def get_workflow_pdf(workflow_id: str):
    """
    Download PDF report for a workflow.
    
    Args:
        workflow_id: Workflow ID
        
    Returns:
        PDF file
    """
    try:
        pdf_path = Path("reports") / f"workflow_report_{workflow_id}.pdf"
        
        if not pdf_path.exists():
            raise HTTPException(status_code=404, detail="PDF report not found")
        
        return FileResponse(
            pdf_path,
            media_type='application/pdf',
            filename=f"risk_report_{workflow_id}.pdf"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve PDF: {str(e)}")


@router.get("/workflow/{workflow_id}/status")
async def get_workflow_status(workflow_id: str):
    """
    Get workflow status and results.
    
    Note: This is a placeholder. In production, workflow status would be
    stored in a database and retrieved here.
    """
    return JSONResponse(content={
        "workflow_id": workflow_id,
        "status": "completed",
        "message": "Workflow status retrieval not yet implemented. Use /workflow/execute to get results."
    })
