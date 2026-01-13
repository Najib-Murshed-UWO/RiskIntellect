"""Schemas for risk analysis endpoint."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class AnalyzeRequest(BaseModel):
    """Request schema for risk analysis."""
    file_id: Optional[str] = Field(
        None,
        description="ID of uploaded file to analyze (if analyzing uploaded file)"
    )
    text: Optional[str] = Field(
        None,
        description="Direct text input for analysis (if not using file_id)"
    )
    options: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Analysis options (use_llm, include_graph, etc.)"
    )

    class Config:
        schema_extra = {
            "example": {
                "file_id": "file_123",
                "options": {
                    "use_llm": True,
                    "include_graph": True,
                    "include_forecast": False
                }
            }
        }


class AnalyzeResponse(BaseModel):
    """Response schema for analysis initiation."""
    analysis_id: str = Field(..., description="Unique identifier for the analysis job")
    status: str = Field(default="queued", description="Analysis status (queued, processing, completed, failed)")
    file_id: Optional[str] = Field(None, description="Associated file ID if used")
    estimated_completion: Optional[str] = Field(
        None,
        description="Estimated completion time (ISO format)"
    )
    message: str = Field(default="Analysis job created successfully", description="Status message")
