"""Pydantic schemas for RiskIntellect API."""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class RiskEntity(BaseModel):
    """Represents an extracted risk entity."""
    entity_type: str = Field(..., description="Type of entity (e.g., 'threat', 'vulnerability', 'asset')")
    text: str = Field(..., description="Extracted text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    start_pos: int = Field(..., description="Start position in source text")
    end_pos: int = Field(..., description="End position in source text")


class RiskClassification(BaseModel):
    """Risk classification information."""
    category: str = Field(..., description="Risk category (e.g., 'Financial', 'Operational', 'Cyber')")
    subcategory: Optional[str] = Field(None, description="Risk subcategory")
    risk_type: str = Field(..., description="Type of risk (e.g., 'Data Breach', 'Market Volatility')")
    tags: List[str] = Field(default_factory=list, description="Additional tags")


class SeverityScore(BaseModel):
    """Risk severity scoring."""
    overall_score: float = Field(..., ge=0.0, le=10.0, description="Overall severity score (0-10)")
    impact_score: float = Field(..., ge=0.0, le=10.0, description="Impact score")
    likelihood_score: float = Field(..., ge=0.0, le=10.0, description="Likelihood score")
    urgency_score: float = Field(..., ge=0.0, le=10.0, description="Urgency score")
    factors: Dict[str, float] = Field(default_factory=dict, description="Contributing factors")


class CausalLink(BaseModel):
    """Represents a causal relationship between risks."""
    source_risk: str = Field(..., description="Source risk identifier")
    target_risk: str = Field(..., description="Target risk identifier")
    relationship: str = Field(..., description="Type of relationship (e.g., 'triggers', 'exacerbates')")
    strength: float = Field(..., ge=0.0, le=1.0, description="Relationship strength")


class Recommendation(BaseModel):
    """Actionable recommendation."""
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed description")
    priority: str = Field(..., description="Priority level (High, Medium, Low)")
    category: str = Field(..., description="Recommendation category")
    estimated_impact: str = Field(..., description="Estimated impact if implemented")


class RiskInsight(BaseModel):
    """Complete risk insight with all analysis components."""
    risk_id: str = Field(..., description="Unique risk identifier")
    source_text: str = Field(..., description="Original source text")
    entities: List[RiskEntity] = Field(default_factory=list, description="Extracted entities")
    classification: RiskClassification = Field(..., description="Risk classification")
    severity: SeverityScore = Field(..., description="Severity scoring")
    recommendations: List[Recommendation] = Field(default_factory=list, description="Recommendations")
    causal_links: List[CausalLink] = Field(default_factory=list, description="Causal relationships")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    timestamp: datetime = Field(default_factory=datetime.now, description="Analysis timestamp")


class DataIngestionRequest(BaseModel):
    """Request model for data ingestion."""
    source_type: str = Field(..., description="Source type: 'csv', 'json', 'text'")
    data: Optional[str] = Field(None, description="Raw data content (for text)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AnalysisRequest(BaseModel):
    """Request model for risk analysis."""
    data_id: Optional[str] = Field(None, description="ID of ingested data")
    text: Optional[str] = Field(None, description="Direct text input for analysis")
    analysis_options: Dict[str, Any] = Field(default_factory=dict, description="Analysis configuration")


class ReportRequest(BaseModel):
    """Request model for report generation."""
    risk_ids: List[str] = Field(..., description="List of risk IDs to include in report")
    format: str = Field(default="pdf", description="Report format: 'pdf' or 'json'")
    include_recommendations: bool = Field(default=True, description="Include recommendations")
    include_causal_analysis: bool = Field(default=True, description="Include causal analysis")
