"""Schemas for file upload endpoint."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class UploadRequest(BaseModel):
    """Request schema for file upload (optional metadata)."""
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Optional metadata about the uploaded file"
    )


class UploadResponse(BaseModel):
    """Response schema for file upload."""
    file_id: str = Field(..., description="Unique identifier for the uploaded file")
    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    file_type: str = Field(..., description="Detected file type (csv, json, txt, pdf)")
    status: str = Field(default="uploaded", description="Upload status")
    uploaded_at: datetime = Field(default_factory=datetime.now, description="Upload timestamp")
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="File metadata"
    )
