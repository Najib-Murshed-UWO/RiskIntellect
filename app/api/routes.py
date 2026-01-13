"""FastAPI routes for RiskIntellect."""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional
import json
import os
import tempfile
from pathlib import Path

from app.models.schemas import (
    DataIngestionRequest, AnalysisRequest, ReportRequest,
    RiskInsight
)
from app.core.ingestion.ingestor import DataIngestor
from app.core.analysis.analyzer import RiskAnalyzer
from app.reports.pdf_generator import PDFReportGenerator


router = APIRouter()
ingestor = DataIngestor()
analyzer = RiskAnalyzer()
pdf_generator = PDFReportGenerator()


@router.post("/ingest", response_model=dict)
async def ingest_data(
    request: Optional[DataIngestionRequest] = None,
    file: Optional[UploadFile] = File(None)
):
    """Ingest structured or unstructured data.
    
    Supports:
    - CSV files (via file upload)
    - JSON files (via file upload)
    - Text data (via request body)
    """
    try:
        if file:
            # Handle file upload
            file_extension = Path(file.filename).suffix.lower()
            content = await file.read()
            
            if file_extension == '.csv':
                # Save to temp file and ingest
                with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.csv') as tmp:
                    tmp.write(content)
                    tmp_path = tmp.name
                
                try:
                    data_id = ingestor.ingest_csv(tmp_path)
                finally:
                    os.unlink(tmp_path)
                
                return {"data_id": data_id, "status": "success", "source_type": "csv"}
            
            elif file_extension == '.json':
                json_data = json.loads(content.decode('utf-8'))
                data_id = ingestor.ingest_json(json_data=json_data)
                return {"data_id": data_id, "status": "success", "source_type": "json"}
            
            else:
                # Treat as text
                text = content.decode('utf-8')
                data_id = ingestor.ingest_text(text)
                return {"data_id": data_id, "status": "success", "source_type": "text"}
        
        elif request:
            # Handle request body
            if request.source_type == 'text' and request.data:
                data_id = ingestor.ingest_text(request.data, request.metadata)
                return {"data_id": data_id, "status": "success", "source_type": "text"}
            elif request.source_type == 'json' and request.data:
                json_data = json.loads(request.data)
                data_id = ingestor.ingest_json(json_data=json_data, metadata=request.metadata)
                return {"data_id": data_id, "status": "success", "source_type": "json"}
            else:
                raise HTTPException(status_code=400, detail="Invalid request format")
        else:
            raise HTTPException(status_code=400, detail="Either file or request body required")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=RiskInsight)
async def analyze_risk(request: AnalysisRequest):
    """Analyze risk from ingested data or direct text input.
    
    Performs:
    - Entity extraction
    - Risk classification
    - Severity scoring
    - Recommendations generation
    - Causal analysis
    """
    try:
        if request.data_id:
            insight = analyzer.analyze_data(request.data_id)
        elif request.text:
            insight = analyzer.analyze_text(request.text, request.analysis_options)
        else:
            raise HTTPException(status_code=400, detail="Either data_id or text required")
        
        return insight
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights/{risk_id}", response_model=RiskInsight)
async def get_insight(risk_id: str):
    """Retrieve a specific risk insight by ID."""
    insight = analyzer.get_insight(risk_id)
    if not insight:
        raise HTTPException(status_code=404, detail=f"Risk insight {risk_id} not found")
    return insight


@router.get("/insights", response_model=List[RiskInsight])
async def get_all_insights():
    """Retrieve all risk insights."""
    insights = analyzer.get_all_insights()
    return insights


@router.post("/report")
async def generate_report(request: ReportRequest):
    """Generate PDF or JSON report for specified risks.
    
    Returns:
    - PDF file for format='pdf'
    - JSON response for format='json'
    """
    try:
        # Retrieve insights
        insights = []
        for risk_id in request.risk_ids:
            insight = analyzer.get_insight(risk_id)
            if insight:
                insights.append(insight)
        
        if not insights:
            raise HTTPException(status_code=404, detail="No valid risk IDs provided")
        
        if request.format.lower() == 'pdf':
            # Generate PDF
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                pdf_path = tmp.name
            
            pdf_generator.generate_report(
                insights,
                pdf_path,
                include_recommendations=request.include_recommendations,
                include_causal_analysis=request.include_causal_analysis
            )
            
            return FileResponse(
                pdf_path,
                media_type='application/pdf',
                filename=f"risk_report_{len(insights)}_risks.pdf"
            )
        
        elif request.format.lower() == 'json':
            # Return JSON
            return JSONResponse(content={
                "risks": [insight.model_dump() for insight in insights],
                "total_risks": len(insights),
                "includes_recommendations": request.include_recommendations,
                "includes_causal_analysis": request.include_causal_analysis
            })
        
        else:
            raise HTTPException(status_code=400, detail="Format must be 'pdf' or 'json'")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "RiskIntellect"}
