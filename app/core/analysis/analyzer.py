"""Main risk analysis orchestrator."""
import uuid
import json
from typing import Dict, Any, Optional
from datetime import datetime
from app.core.analysis.entity_extractor import EntityExtractor
from app.core.analysis.classifier import RiskClassifier
from app.core.analysis.severity_scorer import SeverityScorer
from app.core.insights.generator import InsightsGenerator
from app.core.ingestion.ingestor import DataIngestor
from app.models.schemas import RiskInsight, RiskEntity, RiskClassification, SeverityScore, Recommendation, CausalLink
from app.database.connection import get_db


class RiskAnalyzer:
    """Orchestrates the complete risk analysis pipeline."""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.classifier = RiskClassifier()
        self.severity_scorer = SeverityScorer()
        self.insights_generator = InsightsGenerator()
        self.ingestor = DataIngestor()
        self.db = get_db()
    
    def analyze_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> RiskInsight:
        """Perform complete risk analysis on text.
        
        Args:
            text: Input text to analyze
            metadata: Additional metadata
            
        Returns:
            RiskInsight object
        """
        # Extract entities
        entities = self.entity_extractor.extract_entities(text)
        
        # Classify risk
        classification = self.classifier.classify(text, entities)
        
        # Calculate severity
        severity = self.severity_scorer.calculate_severity(text, classification, entities)
        
        # Generate recommendations
        recommendations = self.insights_generator.generate_recommendations(
            classification, severity, text
        )
        
        # Generate causal links
        causal_links = self.insights_generator.generate_causal_links(
            f"risk_{uuid.uuid4().hex[:8]}", classification, entities
        )
        
        # Create risk insight
        risk_id = f"risk_{uuid.uuid4().hex[:8]}"
        insight = RiskInsight(
            risk_id=risk_id,
            source_text=text,
            entities=entities,
            classification=classification,
            severity=severity,
            recommendations=recommendations,
            causal_links=causal_links,
            metadata=metadata or {}
        )
        
        # Store in database
        self._store_insight(insight)
        
        return insight
    
    def analyze_data(self, data_id: str) -> RiskInsight:
        """Analyze previously ingested data.
        
        Args:
            data_id: ID of ingested data
            
        Returns:
            RiskInsight object
        """
        data = self.ingestor.get_data(data_id)
        if not data:
            raise ValueError(f"Data with ID {data_id} not found")
        
        # Extract text based on source type
        if data['source_type'] == 'text':
            text = data['content']
        elif data['source_type'] == 'csv':
            # Convert CSV to text representation
            import pandas as pd
            df = pd.read_json(data['content'])
            text = df.to_string()
        elif data['source_type'] == 'json':
            # Convert JSON to text representation
            json_data = json.loads(data['content'])
            text = json.dumps(json_data, indent=2)
        else:
            text = str(data['content'])
        
        return self.analyze_text(text, data.get('metadata', {}))
    
    def _store_insight(self, insight: RiskInsight):
        """Store risk insight in database."""
        conn = self.db.get_connection()
        conn.execute("""
            INSERT OR REPLACE INTO risk_insights 
            (risk_id, source_text, entities, classification, severity, 
             recommendations, causal_links, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            insight.risk_id,
            insight.source_text,
            json.dumps([e.model_dump() for e in insight.entities]),
            json.dumps(insight.classification.model_dump()),
            json.dumps(insight.severity.model_dump()),
            json.dumps([r.model_dump() for r in insight.recommendations]),
            json.dumps([c.model_dump() for c in insight.causal_links]),
            json.dumps(insight.metadata)
        ])
    
    def get_insight(self, risk_id: str) -> Optional[RiskInsight]:
        """Retrieve risk insight from database."""
        conn = self.db.get_connection()
        result = conn.execute("""
            SELECT risk_id, source_text, entities, classification, severity,
                   recommendations, causal_links, metadata, created_at
            FROM risk_insights
            WHERE risk_id = ?
        """, [risk_id]).fetchone()
        
        if result:
            return RiskInsight(
                risk_id=result[0],
                source_text=result[1],
                entities=[RiskEntity(**e) for e in json.loads(result[2])],
                classification=RiskClassification(**json.loads(result[3])),
                severity=SeverityScore(**json.loads(result[4])),
                recommendations=[Recommendation(**r) for r in json.loads(result[5])],
                causal_links=[CausalLink(**c) for c in json.loads(result[6])],
                metadata=json.loads(result[7]) if result[7] else {},
                timestamp=result[8]
            )
        return None
    
    def get_all_insights(self) -> list[RiskInsight]:
        """Retrieve all risk insights."""
        conn = self.db.get_connection()
        results = conn.execute("""
            SELECT risk_id, source_text, entities, classification, severity,
                   recommendations, causal_links, metadata, created_at
            FROM risk_insights
            ORDER BY created_at DESC
        """).fetchall()
        
        insights = []
        for result in results:
            insights.append(RiskInsight(
                risk_id=result[0],
                source_text=result[1],
                entities=[RiskEntity(**e) for e in json.loads(result[2])],
                classification=RiskClassification(**json.loads(result[3])),
                severity=SeverityScore(**json.loads(result[4])),
                recommendations=[Recommendation(**r) for r in json.loads(result[5])],
                causal_links=[CausalLink(**c) for c in json.loads(result[6])],
                metadata=json.loads(result[7]) if result[7] else {},
                timestamp=result[8]
            ))
        
        return insights
