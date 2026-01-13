"""Comprehensive workflow service connecting all RiskIntellect modules."""
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path

from app.services.upload_service import UploadService
from app.core.analysis.risk_entity_extractor import RiskEntityExtractor
from app.core.analysis.scoring_engine import RiskScoringEngine, RiskSignals
from app.core.graph.knowledge_graph import RiskKnowledgeGraph, NodeType, RelationshipType
from app.core.forecasting.forecaster import RiskForecaster
from app.services.report_service import ReportService
from app.schemas.analysis import AnalysisResponse, AnalysisStatus


class WorkflowService:
    """
    Orchestrates the complete RiskIntellect workflow:
    upload → extract → score → graph → forecast → pdf → response
    """
    
    def __init__(self):
        """Initialize workflow service with all required components."""
        self.upload_service = UploadService()
        self.entity_extractor = RiskEntityExtractor()
        self.scoring_engine = RiskScoringEngine()
        self.graph_engine = RiskKnowledgeGraph(use_neo4j=False)
        self.forecaster = RiskForecaster(model_type="prophet")
        self.report_service = ReportService()
    
    async def execute_full_workflow(
        self,
        file_id: Optional[str] = None,
        text: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute complete workflow: upload → extract → score → graph → forecast → pdf → response.
        
        Args:
            file_id: ID of uploaded file (if using file upload)
            text: Direct text input (if not using file)
            metadata: Additional metadata
            options: Workflow options:
                - include_graph: Build knowledge graph (default: True)
                - include_forecast: Generate forecasts (default: True)
                - include_pdf: Generate PDF report (default: True)
                - forecast_periods: Number of days to forecast (default: 30)
        
        Returns:
            Complete workflow response with all results
        """
        workflow_id = str(uuid.uuid4())
        options = options or {}
        
        # Default options
        include_graph = options.get("include_graph", True)
        include_forecast = options.get("include_forecast", True)
        include_pdf = options.get("include_pdf", True)
        forecast_periods = options.get("forecast_periods", 30)
        
        workflow_result = {
            "workflow_id": workflow_id,
            "status": "processing",
            "timestamp": datetime.now().isoformat(),
            "steps": {}
        }
        
        try:
            # STEP 1: UPLOAD / INGEST
            source_text, ingestion_result = await self._step_upload(file_id, text, metadata)
            workflow_result["steps"]["upload"] = {
                "status": "completed",
                "ingestion_id": ingestion_result.get("ingestion_id"),
                "row_count": ingestion_result.get("row_count", 0),
                "source_type": ingestion_result.get("source_type", "text")
            }
            
            # STEP 2: EXTRACT ENTITIES
            entities_result = await self._step_extract(source_text)
            workflow_result["steps"]["extract"] = {
                "status": "completed",
                "entities": entities_result
            }
            
            # STEP 3: SCORE RISK
            risk_score = await self._step_score(source_text, entities_result)
            workflow_result["steps"]["score"] = {
                "status": "completed",
                "risk_score": {
                    "severity_score": risk_score.severity_score,
                    "likelihood_probability": risk_score.likelihood_probability,
                    "impact_rating": risk_score.impact_rating,
                    "time_horizon": risk_score.time_horizon,
                    "recommended_action": risk_score.recommended_action,
                    "confidence": risk_score.confidence
                }
            }
            
            # STEP 4: BUILD GRAPH
            graph_data = None
            if include_graph:
                graph_data = await self._step_graph(workflow_id, entities_result, risk_score)
                workflow_result["steps"]["graph"] = {
                    "status": "completed",
                    "graph_id": graph_data.get("graph_id"),
                    "node_count": graph_data.get("node_count", 0),
                    "edge_count": graph_data.get("edge_count", 0)
                }
            else:
                workflow_result["steps"]["graph"] = {"status": "skipped"}
            
            # STEP 5: FORECAST
            forecast_data = None
            if include_forecast:
                forecast_data = await self._step_forecast(risk_score, forecast_periods)
                workflow_result["steps"]["forecast"] = {
                    "status": "completed",
                    "forecast_periods": forecast_periods,
                    "trend": forecast_data.get("trend", "stable"),
                    "forecast_values": forecast_data.get("forecast_values", [])
                }
            else:
                workflow_result["steps"]["forecast"] = {"status": "skipped"}
            
            # STEP 6: GENERATE PDF
            pdf_path = None
            if include_pdf:
                pdf_path = await self._step_pdf(
                    workflow_id,
                    source_text,
                    entities_result,
                    risk_score,
                    graph_data,
                    forecast_data,
                    metadata
                )
                workflow_result["steps"]["pdf"] = {
                    "status": "completed",
                    "pdf_path": str(pdf_path),
                    "file_size_kb": pdf_path.stat().st_size / 1024 if pdf_path.exists() else 0
                }
            else:
                workflow_result["steps"]["pdf"] = {"status": "skipped"}
            
            # STEP 7: BUILD RESPONSE
            workflow_result["status"] = "completed"
            workflow_result["result"] = {
                "workflow_id": workflow_id,
                "entities": entities_result,
                "risk_score": {
                    "severity_score": risk_score.severity_score,
                    "likelihood_probability": risk_score.likelihood_probability,
                    "impact_rating": risk_score.impact_rating,
                    "time_horizon": risk_score.time_horizon,
                    "recommended_action": risk_score.recommended_action,
                    "confidence": risk_score.confidence,
                    "details": risk_score.details
                },
                "graph": graph_data,
                "forecast": forecast_data,
                "pdf_path": str(pdf_path) if pdf_path else None,
                "summary": {
                    "total_entities": len(entities_result.get("entities", [])) if isinstance(entities_result.get("entities"), list) else 0,
                    "severity_level": self._get_severity_level(risk_score.severity_score),
                    "risk_category": entities_result.get("category", "Unknown"),
                    "requires_immediate_action": risk_score.severity_score >= 70
                }
            }
            
        except Exception as e:
            workflow_result["status"] = "failed"
            workflow_result["error"] = str(e)
            workflow_result["error_step"] = self._get_failed_step(workflow_result.get("steps", {}))
        
        return workflow_result
    
    async def _step_upload(
        self,
        file_id: Optional[str],
        text: Optional[str],
        metadata: Optional[Dict[str, Any]]
    ) -> tuple:
        """Step 1: Upload/ingest data."""
        if file_id:
            # Read uploaded file
            source_text = self.upload_service.read_file_content(file_id)
            if not source_text:
                raise ValueError(f"File {file_id} not found")
            
            # Get file metadata
            ingestion_result = {
                "ingestion_id": file_id,
                "source_type": "file",
                "row_count": 1,
                "metadata": metadata or {}
            }
        else:
            # Use direct text input
            source_text = text or ""
            ingestion_result = {
                "ingestion_id": str(uuid.uuid4()),
                "source_type": "text",
                "row_count": 1,
                "metadata": metadata or {}
            }
        
        return source_text, ingestion_result
    
    async def _step_extract(self, source_text: str) -> Dict[str, Any]:
        """Step 2: Extract risk entities."""
        # Extract entities using risk entity extractor
        entities_json = self.entity_extractor.extract_risk_entities(source_text)
        
        # Parse JSON result
        import json
        entities_data = json.loads(entities_json)
        
        return entities_data
    
    async def _step_score(
        self,
        source_text: str,
        entities_result: Dict[str, Any]
    ) -> Any:
        """Step 3: Score risk."""
        # Prepare risk signals
        signals = RiskSignals(
            text=source_text,
            entities=[entities_result] if entities_result else [],
            classification=entities_result.get("classification") if isinstance(entities_result, dict) else None,
            structured_data=entities_result if isinstance(entities_result, dict) else {}
        )
        
        # Calculate risk score
        risk_score = self.scoring_engine.score_risk(signals)
        
        return risk_score
    
    async def _step_graph(
        self,
        workflow_id: str,
        entities_result: Dict[str, Any],
        risk_score: Any
    ) -> Dict[str, Any]:
        """Step 4: Build knowledge graph."""
        # Create new graph instance for this workflow
        graph = RiskKnowledgeGraph(use_neo4j=False)
        graph.graph_id = workflow_id
        
        # Extract entities and create nodes
        if isinstance(entities_result, dict):
            category = entities_result.get("category", "Unknown")
            entities = entities_result.get("entities", [])
            assets = entities_result.get("assets", [])
            
            # Add risk node
            risk_node_id = f"risk_{workflow_id}"
            graph.add_node(
                risk_node_id,
                NodeType.RISK,
                f"Risk: {category}",
                {
                    "severity": risk_score.severity_score,
                    "likelihood": risk_score.likelihood_probability,
                    "impact": risk_score.impact_rating
                }
            )
            
            # Add entity/asset nodes
            for i, entity in enumerate(entities[:5]):  # Limit to 5 entities
                entity_id = f"entity_{workflow_id}_{i}"
                graph.add_node(
                    entity_id,
                    NodeType.ASSET,
                    str(entity),
                    {}
                )
                # Link entity to risk
                graph.add_edge(
                    entity_id,
                    risk_node_id,
                    RelationshipType.AFFECTS,
                    severity=risk_score.severity_score,
                    likelihood=risk_score.likelihood_probability
                )
            
            # Add asset nodes
            for i, asset in enumerate(assets[:5]):  # Limit to 5 assets
                asset_id = f"asset_{workflow_id}_{i}"
                graph.add_node(
                    asset_id,
                    NodeType.ASSET,
                    str(asset),
                    {}
                )
                # Link asset to risk
                graph.add_edge(
                    asset_id,
                    risk_node_id,
                    RelationshipType.AFFECTS,
                    severity=risk_score.severity_score * 0.8,
                    likelihood=risk_score.likelihood_probability * 0.8
                )
        
        # Export graph data
        graph_export = graph.export_to_api_format()
        
        return {
            "graph_id": graph.graph_id,
            "node_count": len(graph_export.nodes),
            "edge_count": len(graph_export.edges),
            "nodes": [
                {
                    "id": node.id,
                    "type": node.type.value if hasattr(node.type, 'value') else str(node.type),
                    "label": node.label,
                    "properties": node.properties
                }
                for node in graph_export.nodes
            ],
            "edges": [
                {
                    "source": edge.source,
                    "target": edge.target,
                    "relationship": edge.relationship.value if hasattr(edge.relationship, 'value') else str(edge.relationship),
                    "severity": edge.severity,
                    "likelihood": edge.likelihood,
                    "weight": edge.weight
                }
                for edge in graph_export.edges
            ],
            "statistics": graph_export.statistics
        }
    
    async def _step_forecast(
        self,
        risk_score: Any,
        periods: int = 30
    ) -> Dict[str, Any]:
        """Step 5: Generate forecast."""
        # Create synthetic time series data based on risk score
        import pandas as pd
        import numpy as np
        from datetime import datetime, timedelta
        
        # Generate historical data (last 30 days)
        dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
        base_value = risk_score.severity_score
        
        # Add some variation
        values = base_value + np.random.normal(0, 5, 30)
        values = np.clip(values, 0, 100)  # Keep in valid range
        
        df = pd.DataFrame({
            'date': dates,
            'severity': values
        })
        
        try:
            # Generate forecast
            forecast_result = self.forecaster.forecast(
                df,
                date_column='date',
                value_column='severity',
                periods=periods,
                frequency='D'
            )
            
            return {
                "forecast_dates": [str(d) for d in forecast_result.forecast_dates],
                "forecast_values": forecast_result.forecast_values,
                "lower_bound": forecast_result.lower_bound,
                "upper_bound": forecast_result.upper_bound,
                "trend": forecast_result.trend,
                "volatility": forecast_result.volatility,
                "confidence": forecast_result.confidence,
                "model_used": forecast_result.model_used
            }
        except Exception as e:
            # Fallback to simple forecast if Prophet fails
            return {
                "forecast_dates": [str(datetime.now() + timedelta(days=i)) for i in range(1, periods + 1)],
                "forecast_values": [risk_score.severity_score] * periods,
                "lower_bound": [max(0, risk_score.severity_score - 10)] * periods,
                "upper_bound": [min(100, risk_score.severity_score + 10)] * periods,
                "trend": "stable",
                "volatility": 5.0,
                "confidence": 0.7,
                "model_used": "simple"
            }
    
    async def _step_pdf(
        self,
        workflow_id: str,
        source_text: str,
        entities_result: Dict[str, Any],
        risk_score: Any,
        graph_data: Optional[Dict[str, Any]],
        forecast_data: Optional[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]]
    ) -> Path:
        """Step 6: Generate PDF report."""
        # Prepare risk data for PDF generator
        risk_data = {
            "metadata": {
                "organization": metadata.get("organization", "RiskIntellect") if metadata else "RiskIntellect",
                "report_period": datetime.now().strftime("%B %Y"),
                "workflow_id": workflow_id
            },
            "risks": [
                {
                    "risk_id": workflow_id,
                    "name": entities_result.get("category", "Risk Analysis") if isinstance(entities_result, dict) else "Risk Analysis",
                    "category": entities_result.get("category", "Unknown") if isinstance(entities_result, dict) else "Unknown",
                    "severity_score": risk_score.severity_score,
                    "impact_score": risk_score.severity_score * 0.9,  # Approximate
                    "likelihood_score": risk_score.likelihood_probability * 100,
                    "description": source_text[:500] if len(source_text) > 500 else source_text,
                    "recommendations": [
                        {
                            "title": risk_score.recommended_action,
                            "description": f"Action required: {risk_score.time_horizon}",
                            "priority": "High" if risk_score.severity_score >= 70 else "Medium",
                            "estimated_impact": f"{risk_score.impact_rating} impact"
                        }
                    ]
                }
            ],
            "forecasts": [
                {
                    "metric": "Risk Severity Score",
                    "current_value": risk_score.severity_score,
                    "forecast_30d": forecast_data.get("forecast_values", [risk_score.severity_score])[29] if forecast_data and len(forecast_data.get("forecast_values", [])) > 29 else risk_score.severity_score,
                    "forecast_90d": forecast_data.get("forecast_values", [risk_score.severity_score])[-1] if forecast_data and forecast_data.get("forecast_values") else risk_score.severity_score,
                    "trend": forecast_data.get("trend", "stable") if forecast_data else "stable"
                }
            ] if forecast_data else None,
            "graph_data": graph_data
        }
        
        # Generate PDF
        output_path = Path("reports") / f"workflow_report_{workflow_id}.pdf"
        output_path.parent.mkdir(exist_ok=True)
        
        pdf_path = await self.report_service.generate_comprehensive_report(
            risk_data,
            output_path,
            include_charts=True
        )
        
        return pdf_path
    
    def _get_severity_level(self, score: float) -> str:
        """Get severity level from score."""
        if score >= 85:
            return "Critical"
        elif score >= 70:
            return "High"
        elif score >= 50:
            return "Medium"
        else:
            return "Low"
    
    def _get_failed_step(self, steps: Dict[str, Any]) -> Optional[str]:
        """Identify which step failed."""
        for step_name, step_data in steps.items():
            if step_data.get("status") == "failed":
                return step_name
        return None
