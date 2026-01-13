"""Risk classification module."""
from typing import Dict, Any, List
from app.models.schemas import RiskClassification


class RiskClassifier:
    """Classifies risks into categories and types."""
    
    def __init__(self):
        # Risk category definitions
        self.categories = {
            'Financial': {
                'keywords': ['financial', 'revenue', 'profit', 'loss', 'cost', 'budget', 
                           'market', 'investment', 'currency', 'exchange rate', 'liquidity'],
                'subcategories': ['Market Risk', 'Credit Risk', 'Operational Financial Risk', 
                                'Liquidity Risk', 'Currency Risk']
            },
            'Cyber': {
                'keywords': ['cyber', 'data breach', 'hack', 'malware', 'ransomware', 
                           'phishing', 'ddos', 'vulnerability', 'exploit', 'security',
                           'encryption', 'authentication', 'access control'],
                'subcategories': ['Data Breach', 'Malware Attack', 'DDoS Attack', 
                                'Phishing', 'Insider Threat', 'Vulnerability Exploitation']
            },
            'Operational': {
                'keywords': ['operational', 'process', 'system failure', 'downtime', 
                           'outage', 'disruption', 'service interruption', 'infrastructure',
                           'supply chain', 'vendor', 'third party'],
                'subcategories': ['System Failure', 'Process Failure', 'Supply Chain Risk',
                                'Vendor Risk', 'Infrastructure Risk']
            },
            'Compliance': {
                'keywords': ['compliance', 'regulation', 'regulatory', 'audit', 'violation',
                           'penalty', 'fine', 'legal', 'lawsuit', 'litigation', 'gdpr',
                           'hipaa', 'sox', 'pci'],
                'subcategories': ['Regulatory Violation', 'Audit Finding', 'Legal Risk',
                                'Privacy Violation']
            },
            'Reputational': {
                'keywords': ['reputation', 'brand', 'public', 'media', 'publicity', 
                           'customer trust', 'stakeholder', 'perception'],
                'subcategories': ['Brand Damage', 'Public Relations Crisis', 
                                'Stakeholder Confidence Loss']
            },
            'Strategic': {
                'keywords': ['strategic', 'competitive', 'market position', 'business model',
                           'innovation', 'disruption', 'technology shift'],
                'subcategories': ['Competitive Risk', 'Market Disruption', 
                                'Technology Obsolescence']
            }
        }
        
        # Risk type patterns
        self.risk_types = {
            'Data Breach': ['data breach', 'data leak', 'information exposure', 'data theft'],
            'Market Volatility': ['market volatility', 'price fluctuation', 'market crash'],
            'System Outage': ['system outage', 'downtime', 'service interruption', 'system failure'],
            'Financial Loss': ['financial loss', 'revenue loss', 'profit loss', 'cost overrun'],
            'Regulatory Violation': ['regulatory violation', 'compliance failure', 'audit finding'],
            'Security Incident': ['security incident', 'security breach', 'unauthorized access']
        }
    
    def classify(self, text: str, entities: List[Any] = None) -> RiskClassification:
        """Classify risk from text and entities.
        
        Args:
            text: Input text
            entities: Extracted entities (optional)
            
        Returns:
            RiskClassification object
        """
        text_lower = text.lower()
        
        # Determine primary category
        category_scores = {}
        for category, info in self.categories.items():
            score = sum(1 for keyword in info['keywords'] if keyword in text_lower)
            category_scores[category] = score
        
        primary_category = max(category_scores.items(), key=lambda x: x[1])[0] if category_scores else 'Operational'
        
        # Determine subcategory
        subcategory = None
        if primary_category in self.categories:
            subcategory_scores = {}
            for subcat in self.categories[primary_category]['subcategories']:
                score = sum(1 for word in subcat.lower().split() if word in text_lower)
                subcategory_scores[subcat] = score
            
            if subcategory_scores:
                subcategory = max(subcategory_scores.items(), key=lambda x: x[1])[0]
        
        # Determine risk type
        risk_type_scores = {}
        for risk_type, patterns in self.risk_types.items():
            score = sum(1 for pattern in patterns if pattern in text_lower)
            risk_type_scores[risk_type] = score
        
        risk_type = max(risk_type_scores.items(), key=lambda x: x[1])[0] if risk_type_scores else 'General Risk'
        
        # Extract tags
        tags = []
        if entities:
            entity_types = set(e.entity_type for e in entities)
            tags.extend(list(entity_types))
        
        # Add severity tags
        severity_words = ['critical', 'high', 'urgent', 'immediate', 'severe']
        for word in severity_words:
            if word in text_lower:
                tags.append(f"{word}_severity")
        
        return RiskClassification(
            category=primary_category,
            subcategory=subcategory,
            risk_type=risk_type,
            tags=tags
        )
