"""Modular Risk Scoring Engine with mathematical models."""
import re
import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import json


class ImpactRating(str, Enum):
    """Impact rating levels."""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    NEGLIGIBLE = "Negligible"


class TimeHorizon(str, Enum):
    """Time horizon categories."""
    IMMEDIATE = "Immediate"  # 0-7 days
    SHORT_TERM = "Short-term"  # 1-4 weeks
    MEDIUM_TERM = "Medium-term"  # 1-6 months
    LONG_TERM = "Long-term"  # 6-12 months
    STRATEGIC = "Strategic"  # > 12 months


class RecommendedAction(str, Enum):
    """Recommended action priorities."""
    IMMEDIATE = "Immediate Action Required"
    URGENT = "Urgent - Address Within 48 Hours"
    HIGH_PRIORITY = "High Priority - Address Within 1 Week"
    MEDIUM_PRIORITY = "Medium Priority - Address Within 1 Month"
    MONITOR = "Monitor and Review"
    LOW_PRIORITY = "Low Priority - Address When Resources Available"


@dataclass
class RiskSignals:
    """Structured and unstructured risk signals."""
    # Structured signals
    structured_data: Dict[str, Any] = field(default_factory=dict)
    
    # Unstructured signals
    text: Optional[str] = None
    entities: List[Dict[str, Any]] = field(default_factory=list)
    classification: Optional[Dict[str, Any]] = None
    
    # Historical data
    historical_incidents: List[Dict[str, Any]] = field(default_factory=list)
    similar_risks: List[Dict[str, Any]] = field(default_factory=list)
    
    # External signals
    threat_intelligence: List[Dict[str, Any]] = field(default_factory=list)
    market_indicators: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RiskScore:
    """Comprehensive risk score output."""
    # Primary outputs
    severity_score: float  # 0-100
    likelihood_probability: float  # 0.0-1.0
    impact_rating: ImpactRating
    time_horizon: TimeHorizon
    recommended_action: RecommendedAction
    
    # Detailed scores
    impact_score: float  # 0-100
    likelihood_score: float  # 0-100
    urgency_score: float  # 0-100
    
    # Additional information
    confidence: float  # 0.0-1.0
    contributing_factors: Dict[str, Any] = field(default_factory=dict)
    risk_matrix_position: Tuple[int, int] = (0, 0)  # (Impact, Likelihood)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'severity_score': self.severity_score,
            'likelihood_probability': self.likelihood_probability,
            'impact_rating': self.impact_rating.value,
            'time_horizon': self.time_horizon.value,
            'recommended_action': self.recommended_action.value,
            'impact_score': self.impact_score,
            'likelihood_score': self.likelihood_score,
            'urgency_score': self.urgency_score,
            'confidence': self.confidence,
            'contributing_factors': self.contributing_factors,
            'risk_matrix_position': self.risk_matrix_position
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2, default=str)


class RiskScoringEngine:
    """
    Modular Risk Scoring Engine.
    
    Mathematical Model:
    
    1. Severity Score (0-100):
       S = w_i * I + w_l * L + w_u * U + C_adj
       
       Where:
       - I = Impact Score (0-100)
       - L = Likelihood Score (0-100)
       - U = Urgency Score (0-100)
       - w_i, w_l, w_u = weights (default: 0.5, 0.3, 0.2)
       - C_adj = Category adjustment factor
    
    2. Impact Score:
       I = I_financial * w_f + I_operational * w_o + I_reputational * w_r
       
       Where:
       - I_financial = Financial impact component (0-100)
       - I_operational = Operational impact component (0-100)
       - I_reputational = Reputational impact component (0-100)
       - w_f, w_o, w_r = weights (default: 0.4, 0.4, 0.2)
    
    3. Likelihood Probability:
       P = sigmoid(L_score / 20) * category_multiplier
       
       Where:
       - L_score = Likelihood score (0-100)
       - sigmoid(x) = 1 / (1 + e^(-x))
       - category_multiplier = Category-specific adjustment
    
    4. Time Horizon:
       T = f(urgency_score, temporal_indicators)
       
    5. Recommended Action:
       A = f(S, P, T) = decision_tree(S, P, T)
    """
    
    def __init__(self, use_ml: bool = False, use_scenario: bool = False):
        """
        Initialize scoring engine.
        
        Args:
            use_ml: Enable ML-based scoring (placeholder)
            use_scenario: Enable scenario-based reasoning (placeholder)
        """
        self.use_ml = use_ml
        self.use_scenario = use_scenario
        
        # Default weights
        self.weights = {
            'impact': 0.5,
            'likelihood': 0.3,
            'urgency': 0.2
        }
        
        self.impact_weights = {
            'financial': 0.4,
            'operational': 0.4,
            'reputational': 0.2
        }
        
        # Category multipliers
        self.category_multipliers = {
            'Cyber': 1.2,
            'Financial': 1.1,
            'Compliance': 1.15,
            'Operational': 1.0,
            'Reputational': 0.9,
            'Strategic': 0.85
        }
        
        # Initialize ML and scenario modules (placeholders)
        if use_ml:
            self.ml_scorer = self._init_ml_scorer()
        if use_scenario:
            self.scenario_analyzer = self._init_scenario_analyzer()
    
    def score_risk(self, signals: RiskSignals) -> RiskScore:
        """
        Calculate comprehensive risk score.
        
        Args:
            signals: RiskSignals object with structured and unstructured data
            
        Returns:
            RiskScore object with all scoring components
        """
        # Choose scoring method
        if self.use_ml:
            return self._score_with_ml(signals)
        elif self.use_scenario:
            return self._score_with_scenario(signals)
        else:
            return self._score_default(signals)
    
    def _score_default(self, signals: RiskSignals) -> RiskScore:
        """Default rule-based scoring algorithm."""
        # Extract signals
        text = signals.text or ""
        text_lower = text.lower()
        classification = signals.classification or {}
        entities = signals.entities or []
        structured = signals.structured_data or {}
        
        # Calculate component scores
        impact_score = self._calculate_impact_score_default(
            text, text_lower, classification, entities, structured
        )
        
        likelihood_score = self._calculate_likelihood_score_default(
            text, text_lower, classification, entities, structured, signals
        )
        
        urgency_score = self._calculate_urgency_score_default(
            text, text_lower, classification, entities
        )
        
        # Calculate severity score (weighted sum)
        severity_score = (
            self.weights['impact'] * impact_score +
            self.weights['likelihood'] * likelihood_score +
            self.weights['urgency'] * urgency_score
        )
        
        # Apply category adjustment
        category = classification.get('category', 'Operational')
        category_mult = self.category_multipliers.get(category, 1.0)
        severity_score = min(100.0, severity_score * category_mult)
        
        # Calculate likelihood probability (sigmoid transformation)
        likelihood_probability = self._sigmoid(likelihood_score / 20.0)
        
        # Determine impact rating
        impact_rating = self._score_to_impact_rating(impact_score)
        
        # Determine time horizon
        time_horizon = self._determine_time_horizon(urgency_score, text_lower)
        
        # Determine recommended action
        recommended_action = self._determine_recommended_action(
            severity_score, likelihood_probability, urgency_score
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(signals, impact_score, likelihood_score)
        
        # Risk matrix position (5x5 matrix)
        risk_matrix_position = self._calculate_risk_matrix_position(impact_score, likelihood_score)
        
        # Contributing factors
        contributing_factors = self._extract_contributing_factors(
            text_lower, classification, entities, structured
        )
        
        return RiskScore(
            severity_score=round(severity_score, 2),
            likelihood_probability=round(likelihood_probability, 3),
            impact_rating=impact_rating,
            time_horizon=time_horizon,
            recommended_action=recommended_action,
            impact_score=round(impact_score, 2),
            likelihood_score=round(likelihood_score, 2),
            urgency_score=round(urgency_score, 2),
            confidence=round(confidence, 3),
            contributing_factors=contributing_factors,
            risk_matrix_position=risk_matrix_position
        )
    
    def _calculate_impact_score_default(
        self,
        text: str,
        text_lower: str,
        classification: Dict[str, Any],
        entities: List[Dict[str, Any]],
        structured: Dict[str, Any]
    ) -> float:
        """Calculate impact score using default algorithm."""
        # Start with base score
        score = 50.0
        
        # Financial impact component
        financial_score = self._calculate_financial_impact(text, text_lower, structured)
        
        # Operational impact component
        operational_score = self._calculate_operational_impact(text_lower, entities)
        
        # Reputational impact component
        reputational_score = self._calculate_reputational_impact(text_lower, classification)
        
        # Weighted combination
        impact_score = (
            self.impact_weights['financial'] * financial_score +
            self.impact_weights['operational'] * operational_score +
            self.impact_weights['reputational'] * reputational_score
        )
        
        # Keyword-based adjustments
        impact_keywords = {
            'critical': 30.0,
            'catastrophic': 35.0,
            'devastating': 30.0,
            'high': 20.0,
            'significant': 15.0,
            'major': 15.0,
            'medium': 10.0,
            'moderate': 8.0,
            'low': -10.0,
            'minor': -15.0
        }
        
        for keyword, adjustment in impact_keywords.items():
            if keyword in text_lower:
                impact_score += adjustment
                break  # Use first match
        
        # Entity-based adjustments
        if entities:
            critical_entity_types = ['database', 'payment', 'customer data', 'financial system']
            for entity in entities:
                entity_type = entity.get('type', '').lower()
                if any(critical in entity_type for critical in critical_entity_types):
                    impact_score += 10.0
        
        # Normalize to 0-100
        return max(0.0, min(100.0, impact_score))
    
    def _calculate_financial_impact(
        self,
        text: str,
        text_lower: str,
        structured: Dict[str, Any]
    ) -> float:
        """Calculate financial impact component."""
        score = 50.0
        
        # Extract financial amounts from text
        financial_patterns = [
            (r'\$[\d,]+(?:\.\d{2})?[MmBb]', 40.0),  # Millions/Billions
            (r'\$[\d,]+(?:\.\d{2})?[Kk]', 20.0),  # Thousands
            (r'\$[\d,]+(?:\.\d{2})?', 10.0),  # General amounts
            (r'[\d,]+(?:\.\d{2})?\s*(?:million|billion)', 40.0),
        ]
        
        max_financial_score = 0.0
        for pattern, base_score in financial_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                # Extract numeric value
                for match in matches:
                    value = self._extract_numeric_value(match)
                    if value:
                        # Scale score based on amount
                        if 'M' in match.upper() or 'million' in match.lower():
                            score = min(100.0, base_score + (value / 10))
                        elif 'B' in match.upper() or 'billion' in match.lower():
                            score = min(100.0, base_score + (value / 100))
                        elif 'K' in match.upper() or 'thousand' in match.lower():
                            score = min(100.0, base_score + (value / 1000))
                        else:
                            score = min(100.0, base_score + (value / 100000))
                        max_financial_score = max(max_financial_score, score)
        
        # Check structured data
        if 'financial_impact' in structured:
            financial_value = structured['financial_impact']
            if isinstance(financial_value, (int, float)):
                if financial_value >= 1000000:
                    score = min(100.0, 40.0 + (financial_value / 10000000))
                elif financial_value >= 1000:
                    score = min(100.0, 20.0 + (financial_value / 50000))
                else:
                    score = min(100.0, 10.0 + (financial_value / 5000))
                max_financial_score = max(max_financial_score, score)
        
        return max_financial_score if max_financial_score > 0 else score
    
    def _calculate_operational_impact(
        self,
        text_lower: str,
        entities: List[Dict[str, Any]]
    ) -> float:
        """Calculate operational impact component."""
        score = 50.0
        
        # Operational impact keywords
        operational_keywords = {
            'complete': 40.0,
            'total': 35.0,
            'system failure': 30.0,
            'downtime': 25.0,
            'outage': 25.0,
            'disruption': 20.0,
            'significant': 15.0,
            'partial': 10.0,
            'minor': -10.0
        }
        
        for keyword, adjustment in operational_keywords.items():
            if keyword in text_lower:
                score += adjustment
                break
        
        # Entity-based impact
        critical_systems = ['production', 'database', 'server', 'network', 'payment']
        for entity in entities:
            entity_name = entity.get('name', '').lower()
            if any(critical in entity_name for critical in critical_systems):
                score += 15.0
        
        return max(0.0, min(100.0, score))
    
    def _calculate_reputational_impact(
        self,
        text_lower: str,
        classification: Dict[str, Any]
    ) -> float:
        """Calculate reputational impact component."""
        score = 50.0
        
        # Reputational keywords
        reputational_keywords = {
            'brand damage': 30.0,
            'reputation': 25.0,
            'public': 20.0,
            'media': 20.0,
            'customer trust': 25.0,
            'stakeholder': 15.0
        }
        
        for keyword, adjustment in reputational_keywords.items():
            if keyword in text_lower:
                score += adjustment
                break
        
        # Category-based adjustment
        if classification.get('category') == 'Reputational':
            score += 20.0
        
        return max(0.0, min(100.0, score))
    
    def _calculate_likelihood_score_default(
        self,
        text: str,
        text_lower: str,
        classification: Dict[str, Any],
        entities: List[Dict[str, Any]],
        structured: Dict[str, Any],
        signals: RiskSignals
    ) -> float:
        """Calculate likelihood score using default algorithm."""
        score = 50.0
        
        # Extract probability from text
        probability = self._extract_probability(text, text_lower)
        if probability is not None:
            score = probability * 100.0
        
        # Likelihood keywords
        likelihood_keywords = {
            'certain': 90.0,
            'guaranteed': 95.0,
            'inevitable': 90.0,
            'likely': 70.0,
            'probable': 65.0,
            'expected': 60.0,
            'imminent': 75.0,
            'possible': 40.0,
            'potential': 35.0,
            'unlikely': 20.0,
            'improbable': 15.0,
            'rare': 10.0
        }
        
        for keyword, base_score in likelihood_keywords.items():
            if keyword in text_lower:
                if probability is None:  # Only use keywords if no explicit probability
                    score = base_score
                break
        
        # Historical data adjustment
        if signals.historical_incidents:
            incident_rate = len(signals.historical_incidents) / max(1, len(signals.similar_risks))
            score += min(20.0, incident_rate * 20.0)
        
        # Threat intelligence adjustment
        if signals.threat_intelligence:
            active_threats = sum(1 for threat in signals.threat_intelligence 
                               if threat.get('active', False))
            if active_threats > 0:
                score += min(15.0, active_threats * 5.0)
        
        # Structured data
        if 'likelihood' in structured:
            structured_likelihood = structured['likelihood']
            if isinstance(structured_likelihood, (int, float)):
                score = (score + structured_likelihood * 100) / 2
            elif isinstance(structured_likelihood, str):
                likelihood_map = {
                    'almost_certain': 90.0,
                    'likely': 70.0,
                    'possible': 40.0,
                    'unlikely': 20.0,
                    'rare': 10.0
                }
                score = likelihood_map.get(structured_likelihood.lower(), score)
        
        return max(0.0, min(100.0, score))
    
    def _calculate_urgency_score_default(
        self,
        text: str,
        text_lower: str,
        classification: Dict[str, Any],
        entities: List[Dict[str, Any]]
    ) -> float:
        """Calculate urgency score using default algorithm."""
        score = 50.0
        
        # Urgency keywords
        urgency_keywords = {
            'immediate': 90.0,
            'urgent': 85.0,
            'asap': 80.0,
            'emergency': 90.0,
            'critical': 85.0,
            'now': 75.0,
            'soon': 60.0,
            'prompt': 55.0,
            'eventual': 30.0,
            'future': 25.0,
            'long-term': 20.0
        }
        
        for keyword, base_score in urgency_keywords.items():
            if keyword in text_lower:
                score = base_score
                break
        
        # Temporal patterns
        temporal_patterns = [
            (r'within\s+\d+\s+hours?', 85.0),
            (r'within\s+\d+\s+days?', 70.0),
            (r'within\s+\d+\s+weeks?', 50.0),
            (r'within\s+\d+\s+months?', 30.0),
        ]
        
        for pattern, base_score in temporal_patterns:
            if re.search(pattern, text_lower):
                score = max(score, base_score)
                break
        
        return max(0.0, min(100.0, score))
    
    def _extract_probability(self, text: str, text_lower: str) -> Optional[float]:
        """Extract probability value from text."""
        # Percentage patterns
        percentage_pattern = r'(\d+)%'
        matches = re.findall(percentage_pattern, text)
        if matches:
            return float(matches[0]) / 100.0
        
        # Probability keywords
        probability_map = {
            'certain': 1.0,
            'guaranteed': 1.0,
            'almost certain': 0.9,
            'likely': 0.7,
            'probable': 0.65,
            'possible': 0.4,
            'unlikely': 0.2,
            'rare': 0.1
        }
        
        for keyword, prob in probability_map.items():
            if keyword in text_lower:
                return prob
        
        return None
    
    def _extract_numeric_value(self, text: str) -> Optional[float]:
        """Extract numeric value from text."""
        # Remove currency symbols and extract number
        number_str = re.sub(r'[^\d.]', '', text)
        try:
            return float(number_str)
        except ValueError:
            return None
    
    def _sigmoid(self, x: float) -> float:
        """Sigmoid function for probability transformation."""
        return 1.0 / (1.0 + math.exp(-x))
    
    def _score_to_impact_rating(self, score: float) -> ImpactRating:
        """Convert impact score to rating."""
        if score >= 80:
            return ImpactRating.CRITICAL
        elif score >= 60:
            return ImpactRating.HIGH
        elif score >= 40:
            return ImpactRating.MEDIUM
        elif score >= 20:
            return ImpactRating.LOW
        else:
            return ImpactRating.NEGLIGIBLE
    
    def _determine_time_horizon(
        self,
        urgency_score: float,
        text_lower: str
    ) -> TimeHorizon:
        """Determine time horizon based on urgency and temporal indicators."""
        # Check for explicit time references
        if re.search(r'(immediate|now|asap|today)', text_lower):
            return TimeHorizon.IMMEDIATE
        if re.search(r'(within.*week|next.*week|7.*days)', text_lower):
            return TimeHorizon.SHORT_TERM
        if re.search(r'(within.*month|next.*month|30.*days)', text_lower):
            return TimeHorizon.MEDIUM_TERM
        if re.search(r'(within.*year|next.*year|12.*months)', text_lower):
            return TimeHorizon.LONG_TERM
        if re.search(r'(long.term|strategic|future)', text_lower):
            return TimeHorizon.STRATEGIC
        
        # Determine based on urgency score
        if urgency_score >= 80:
            return TimeHorizon.IMMEDIATE
        elif urgency_score >= 60:
            return TimeHorizon.SHORT_TERM
        elif urgency_score >= 40:
            return TimeHorizon.MEDIUM_TERM
        elif urgency_score >= 20:
            return TimeHorizon.LONG_TERM
        else:
            return TimeHorizon.STRATEGIC
    
    def _determine_recommended_action(
        self,
        severity_score: float,
        likelihood_probability: float,
        urgency_score: float
    ) -> RecommendedAction:
        """Determine recommended action using decision tree."""
        # High severity + high likelihood + high urgency = Immediate
        if severity_score >= 80 and likelihood_probability >= 0.7 and urgency_score >= 80:
            return RecommendedAction.IMMEDIATE
        
        # High severity + high likelihood = Urgent
        if severity_score >= 70 and likelihood_probability >= 0.6:
            return RecommendedAction.URGENT
        
        # High severity or high urgency = High Priority
        if severity_score >= 60 or urgency_score >= 70:
            return RecommendedAction.HIGH_PRIORITY
        
        # Medium severity = Medium Priority
        if severity_score >= 40:
            return RecommendedAction.MEDIUM_PRIORITY
        
        # Low severity + low likelihood = Monitor
        if severity_score < 40 and likelihood_probability < 0.3:
            return RecommendedAction.MONITOR
        
        # Default to Low Priority
        return RecommendedAction.LOW_PRIORITY
    
    def _calculate_confidence(
        self,
        signals: RiskSignals,
        impact_score: float,
        likelihood_score: float
    ) -> float:
        """Calculate confidence in scoring."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence with more signals
        signal_count = 0
        if signals.text:
            signal_count += 1
        if signals.classification:
            signal_count += 1
        if signals.entities:
            signal_count += 1
        if signals.structured_data:
            signal_count += 1
        
        confidence += min(0.3, signal_count * 0.1)
        
        # Increase confidence with historical data
        if signals.historical_incidents:
            confidence += 0.1
        
        # Increase confidence with explicit values
        if signals.structured_data.get('financial_impact'):
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _calculate_risk_matrix_position(
        self,
        impact_score: float,
        likelihood_score: float
    ) -> Tuple[int, int]:
        """Calculate position in 5x5 risk matrix."""
        # Map scores to 1-5 scale
        impact_level = min(5, max(1, int(impact_score / 20) + 1))
        likelihood_level = min(5, max(1, int(likelihood_score / 20) + 1))
        
        return (impact_level, likelihood_level)
    
    def _extract_contributing_factors(
        self,
        text_lower: str,
        classification: Dict[str, Any],
        entities: List[Dict[str, Any]],
        structured: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Extract contributing factors to the risk score."""
        factors = {
            'category': classification.get('category', 'Unknown'),
            'entity_count': len(entities),
            'has_financial_data': 'financial_impact' in structured,
            'has_historical_data': False,  # Would be set from signals
            'keyword_matches': {}
        }
        
        return factors
    
    # ML Scoring Placeholder
    def _score_with_ml(self, signals: RiskSignals) -> RiskScore:
        """Score risk using ML model (placeholder)."""
        # TODO: Implement ML-based scoring
        # 1. Feature extraction from signals
        # 2. Load trained ML model
        # 3. Predict scores using model
        # 4. Return RiskScore
        
        # Placeholder: fallback to default
        return self._score_default(signals)
    
    def _init_ml_scorer(self):
        """Initialize ML scoring model (placeholder)."""
        # TODO: Load trained model
        # Example:
        # import joblib
        # self.ml_model = joblib.load('models/risk_scoring_model.pkl')
        return None
    
    # Scenario Reasoning Placeholder
    def _score_with_scenario(self, signals: RiskSignals) -> RiskScore:
        """Score risk using scenario-based reasoning (placeholder)."""
        # TODO: Implement scenario-based scoring
        # 1. Identify relevant scenarios
        # 2. Calculate scores for each scenario
        # 3. Aggregate scenario scores
        # 4. Apply scenario weights
        # 5. Return RiskScore
        
        # Placeholder: fallback to default
        return self._score_default(signals)
    
    def _init_scenario_analyzer(self):
        """Initialize scenario analyzer (placeholder)."""
        # TODO: Load scenario definitions
        # Example:
        # self.scenarios = load_scenarios('config/scenarios.json')
        return None


def score_risk(
    text: Optional[str] = None,
    structured_data: Optional[Dict[str, Any]] = None,
    classification: Optional[Dict[str, Any]] = None,
    entities: Optional[List[Dict[str, Any]]] = None,
    use_ml: bool = False,
    use_scenario: bool = False
) -> Dict[str, Any]:
    """
    Convenience function to score risk.
    
    Args:
        text: Unstructured text input
        structured_data: Structured risk data
        classification: Risk classification
        entities: Extracted entities
        use_ml: Use ML-based scoring
        use_scenario: Use scenario-based reasoning
        
    Returns:
        Dictionary with risk score results
    """
    engine = RiskScoringEngine(use_ml=use_ml, use_scenario=use_scenario)
    
    signals = RiskSignals(
        text=text,
        structured_data=structured_data or {},
        classification=classification,
        entities=entities or []
    )
    
    score = engine.score_risk(signals)
    return score.to_dict()
