"""Risk severity scoring module."""
import re
from typing import Dict, Any, List
from app.models.schemas import SeverityScore


class SeverityScorer:
    """Calculates risk severity scores."""
    
    def __init__(self):
        # Impact indicators
        self.impact_keywords = {
            'critical': ['catastrophic', 'devastating', 'complete', 'total', 'entire', 
                        'all', 'critical', 'severe'],
            'high': ['significant', 'major', 'substantial', 'considerable', 'serious'],
            'medium': ['moderate', 'modest', 'some', 'partial'],
            'low': ['minor', 'negligible', 'minimal', 'small']
        }
        
        # Likelihood indicators
        self.likelihood_keywords = {
            'high': ['likely', 'probable', 'expected', 'imminent', 'certain', 'guaranteed'],
            'medium': ['possible', 'potential', 'may', 'might', 'could'],
            'low': ['unlikely', 'improbable', 'rare', 'remote', 'slight']
        }
        
        # Urgency indicators
        self.urgency_keywords = {
            'high': ['urgent', 'immediate', 'asap', 'now', 'critical', 'emergency'],
            'medium': ['soon', 'prompt', 'timely'],
            'low': ['eventual', 'future', 'long-term']
        }
        
        # Financial impact patterns
        self.financial_patterns = [
            (r'\$[\d,]+(?:\.\d{2})?[Mm]', 10.0),  # Millions
            (r'\$[\d,]+(?:\.\d{2})?[Kk]', 5.0),  # Thousands
            (r'\$[\d,]+(?:\.\d{2})?', 3.0),  # General amounts
            (r'\d+%', 2.0),  # Percentages
        ]
    
    def calculate_severity(self, text: str, classification: Any, 
                          entities: List[Any] = None) -> SeverityScore:
        """Calculate severity score for a risk.
        
        Args:
            text: Input text
            classification: RiskClassification object
            entities: Extracted entities (optional)
            
        Returns:
            SeverityScore object
        """
        text_lower = text.lower()
        
        # Calculate impact score
        impact_score = self._calculate_impact_score(text_lower, classification)
        
        # Calculate likelihood score
        likelihood_score = self._calculate_likelihood_score(text_lower)
        
        # Calculate urgency score
        urgency_score = self._calculate_urgency_score(text_lower)
        
        # Calculate overall score (weighted average)
        overall_score = (impact_score * 0.5 + likelihood_score * 0.3 + urgency_score * 0.2)
        
        # Collect contributing factors
        factors = {
            'impact_keywords': self._count_keywords(text_lower, self.impact_keywords),
            'likelihood_keywords': self._count_keywords(text_lower, self.likelihood_keywords),
            'urgency_keywords': self._count_keywords(text_lower, self.urgency_keywords),
            'financial_mentions': len(re.findall(r'\$[\d,]+', text)),
            'entity_count': len(entities) if entities else 0
        }
        
        # Adjust based on category
        category_multipliers = {
            'Cyber': 1.2,
            'Financial': 1.1,
            'Compliance': 1.15,
            'Operational': 1.0,
            'Reputational': 0.9,
            'Strategic': 0.85
        }
        
        category_mult = category_multipliers.get(classification.category, 1.0)
        overall_score = min(10.0, overall_score * category_mult)
        
        return SeverityScore(
            overall_score=round(overall_score, 2),
            impact_score=round(impact_score, 2),
            likelihood_score=round(likelihood_score, 2),
            urgency_score=round(urgency_score, 2),
            factors=factors
        )
    
    def _calculate_impact_score(self, text_lower: str, classification: Any) -> float:
        """Calculate impact score."""
        score = 5.0  # Base score
        
        # Check for impact keywords
        for level, keywords in self.impact_keywords.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                if level == 'critical':
                    score += 3.0 * matches
                elif level == 'high':
                    score += 2.0 * matches
                elif level == 'medium':
                    score += 1.0 * matches
                elif level == 'low':
                    score -= 1.0 * matches
        
        # Check for financial amounts
        for pattern, weight in self.financial_patterns:
            matches = len(re.findall(pattern, text_lower))
            if matches > 0:
                score += min(weight * matches, 3.0)
        
        # Category-based adjustments
        if classification.category == 'Cyber':
            score += 1.0
        elif classification.category == 'Financial':
            score += 0.5
        
        return min(10.0, max(0.0, score))
    
    def _calculate_likelihood_score(self, text_lower: str) -> float:
        """Calculate likelihood score."""
        score = 5.0  # Base score
        
        for level, keywords in self.likelihood_keywords.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                if level == 'high':
                    score += 2.5 * matches
                elif level == 'medium':
                    score += 1.0 * matches
                elif level == 'low':
                    score -= 1.5 * matches
        
        return min(10.0, max(0.0, score))
    
    def _calculate_urgency_score(self, text_lower: str) -> float:
        """Calculate urgency score."""
        score = 5.0  # Base score
        
        for level, keywords in self.urgency_keywords.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                if level == 'high':
                    score += 3.0 * matches
                elif level == 'medium':
                    score += 1.5 * matches
                elif level == 'low':
                    score -= 1.0 * matches
        
        return min(10.0, max(0.0, score))
    
    def _count_keywords(self, text: str, keyword_dict: Dict[str, List[str]]) -> int:
        """Count keyword matches."""
        total = 0
        for keywords in keyword_dict.values():
            total += sum(1 for kw in keywords if kw in text)
        return total
