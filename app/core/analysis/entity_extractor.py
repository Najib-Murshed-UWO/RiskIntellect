"""Risk entity extraction using NLP."""
import re
from typing import List, Dict, Any
from app.models.schemas import RiskEntity


class EntityExtractor:
    """Extracts risk-related entities from text."""
    
    def __init__(self):
        # Risk-related keywords and patterns
        self.risk_keywords = {
            'threat': ['breach', 'attack', 'hack', 'malware', 'ransomware', 'phishing', 
                      'ddos', 'exploit', 'vulnerability', 'threat', 'risk', 'danger'],
            'vulnerability': ['vulnerability', 'weakness', 'flaw', 'gap', 'exposure', 
                            'weak point', 'security hole', 'backdoor'],
            'asset': ['server', 'database', 'network', 'system', 'application', 'data', 
                     'infrastructure', 'endpoint', 'cloud', 'service'],
            'impact': ['loss', 'damage', 'downtime', 'outage', 'compromise', 'exposure',
                      'leak', 'theft', 'disruption', 'failure'],
            'control': ['firewall', 'encryption', 'authentication', 'monitoring', 
                       'backup', 'access control', 'security policy']
        }
        
        # Financial risk patterns
        self.financial_patterns = [
            r'\$[\d,]+(?:\.\d{2})?',  # Currency amounts
            r'\d+%',  # Percentages
            r'(?:loss|gain|revenue|profit|cost|expense|budget)\s+of\s+\$?[\d,]+',
        ]
        
        # Cyber risk patterns
        self.cyber_patterns = [
            r'(?:data|information|personal|sensitive)\s+(?:breach|leak|exposure|theft)',
            r'(?:unauthorized|illegal|malicious)\s+(?:access|entry|activity)',
            r'(?:ransomware|malware|virus|trojan|worm)',
        ]
    
    def extract_entities(self, text: str) -> List[RiskEntity]:
        """Extract risk entities from text.
        
        Args:
            text: Input text
            
        Returns:
            List of extracted entities
        """
        entities = []
        text_lower = text.lower()
        
        # Extract keyword-based entities
        for entity_type, keywords in self.risk_keywords.items():
            for keyword in keywords:
                pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)
                for match in pattern.finditer(text):
                    # Extract context around the match
                    start = max(0, match.start() - 20)
                    end = min(len(text), match.end() + 20)
                    context = text[start:end]
                    
                    entities.append(RiskEntity(
                        entity_type=entity_type,
                        text=context.strip(),
                        confidence=0.7,  # Base confidence
                        start_pos=match.start(),
                        end_pos=match.end()
                    ))
        
        # Extract pattern-based entities
        all_patterns = self.financial_patterns + self.cyber_patterns
        for pattern_str in all_patterns:
            pattern = re.compile(pattern_str, re.IGNORECASE)
            for match in pattern.finditer(text):
                entities.append(RiskEntity(
                    entity_type='risk_indicator',
                    text=match.group(),
                    confidence=0.8,
                    start_pos=match.start(),
                    end_pos=match.end()
                ))
        
        # Remove duplicates and sort by position
        seen = set()
        unique_entities = []
        for entity in entities:
            key = (entity.start_pos, entity.end_pos, entity.entity_type)
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return sorted(unique_entities, key=lambda x: x.start_pos)
    
    def extract_risk_indicators(self, text: str) -> Dict[str, Any]:
        """Extract risk indicators and metrics.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of risk indicators
        """
        indicators = {
            'financial_mentions': len(re.findall(r'\$[\d,]+', text)),
            'percentage_mentions': len(re.findall(r'\d+%', text)),
            'threat_mentions': sum(1 for kw in self.risk_keywords['threat'] if kw in text.lower()),
            'vulnerability_mentions': sum(1 for kw in self.risk_keywords['vulnerability'] if kw in text.lower()),
            'severity_keywords': ['critical', 'high', 'severe', 'urgent', 'immediate'],
            'detected_severity': self._detect_severity_level(text)
        }
        
        return indicators
    
    def _detect_severity_level(self, text: str) -> str:
        """Detect severity level from text."""
        text_lower = text.lower()
        
        critical_keywords = ['critical', 'severe', 'catastrophic', 'emergency', 'urgent']
        high_keywords = ['high', 'significant', 'major', 'serious']
        medium_keywords = ['medium', 'moderate', 'modest']
        low_keywords = ['low', 'minor', 'negligible']
        
        if any(kw in text_lower for kw in critical_keywords):
            return 'Critical'
        elif any(kw in text_lower for kw in high_keywords):
            return 'High'
        elif any(kw in text_lower for kw in medium_keywords):
            return 'Medium'
        elif any(kw in text_lower for kw in low_keywords):
            return 'Low'
        else:
            return 'Unknown'
