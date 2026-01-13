"""Schemas for analysis results."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class AnalysisStatus(str, Enum):
    """Analysis job status."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RiskScore(BaseModel):
    """Risk severity score model."""
    overall: float = Field(..., ge=0.0, le=10.0, description="Overall risk score (0-10)")
    impact: float = Field(..., ge=0.0, le=10.0, description="Impact score (0-10)")
    likelihood: float = Field(..., ge=0.0, le=10.0, description="Likelihood score (0-10)")
    urgency: float = Field(..., ge=0.0, le=10.0, description="Urgency score (0-10)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in scoring (0-1)")


class Entity(BaseModel):
    """Extracted entity model."""
    type: str = Field(..., description="Entity type (threat, vulnerability, asset, etc.)")
    text: str = Field(..., description="Extracted text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")
    start_pos: int = Field(..., description="Start position in source text")
    end_pos: int = Field(..., description="End position in source text")


class Classification(BaseModel):
    """Risk classification model."""
    category: str = Field(..., description="Risk category (Financial, Cyber, Operational, etc.)")
    subcategory: Optional[str] = Field(None, description="Risk subcategory")
    risk_type: str = Field(..., description="Specific risk type")
    tags: List[str] = Field(default_factory=list, description="Additional tags")


class Recommendation(BaseModel):
    """Recommendation model."""
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed description")
    priority: str = Field(..., description="Priority level (High, Medium, Low)")
    estimated_impact: str = Field(..., description="Estimated impact if implemented")


class GraphNode(BaseModel):
    """Graph node model."""
    id: str = Field(..., description="Node identifier")
    type: str = Field(..., description="Node type")
    label: str = Field(..., description="Node label")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Node properties")


class GraphEdge(BaseModel):
    """Graph edge model."""
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    relationship: str = Field(..., description="Relationship type")
    weight: float = Field(..., ge=0.0, le=1.0, description="Relationship weight")


class GraphData(BaseModel):
    """Graph structure model."""
    nodes: List[GraphNode] = Field(default_factory=list, description="Graph nodes")
    edges: List[GraphEdge] = Field(default_factory=list, description="Graph edges")


class LLMInsight(BaseModel):
    """LLM-generated insight model."""
    summary: str = Field(..., description="LLM-generated summary")
    key_findings: List[str] = Field(default_factory=list, description="Key findings")
    causal_reasoning: Optional[str] = Field(None, description="Causal reasoning")
    model_used: str = Field(..., description="LLM model used")
    tokens_used: Optional[int] = Field(None, description="Tokens consumed")


class AnalysisResponse(BaseModel):
    """Complete analysis response model."""
    analysis_id: str = Field(..., description="Analysis identifier")
    status: AnalysisStatus = Field(..., description="Analysis status")
    file_id: Optional[str] = Field(None, description="Associated file ID")
    
    # Core analysis results
    source_text: Optional[str] = Field(None, description="Source text analyzed")
    entities: List[Entity] = Field(default_factory=list, description="Extracted entities")
    classification: Optional[Classification] = Field(None, description="Risk classification")
    risk_score: Optional[RiskScore] = Field(None, description="Risk severity score")
    
    # Advanced features (placeholders)
    llm_insights: Optional[LLMInsight] = Field(None, description="LLM-generated insights")
    graph_data: Optional[GraphData] = Field(None, description="Graph relationship data")
    recommendations: List[Recommendation] = Field(default_factory=list, description="Recommendations")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now, description="Analysis creation time")
    completed_at: Optional[datetime] = Field(None, description="Analysis completion time")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    error_message: Optional[str] = Field(None, description="Error message if failed")
