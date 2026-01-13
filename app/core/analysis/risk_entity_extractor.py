"""Advanced risk entity extraction with domain-specific taxonomy."""
import re
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum


class RiskCategory(str, Enum):
    """Risk categories based on ISO 31000 and industry standards."""
    CYBER = "Cyber"
    FINANCIAL = "Financial"
    OPERATIONAL = "Operational"
    COMPLIANCE = "Compliance"
    REPUTATIONAL = "Reputational"
    STRATEGIC = "Strategic"
    TECHNOLOGY = "Technology"
    HUMAN_RESOURCE = "Human Resource"
    ENVIRONMENTAL = "Environmental"
    LEGAL = "Legal"


class ImpactLevel(str, Enum):
    """Impact severity levels."""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    NEGLIGIBLE = "Negligible"


class LikelihoodLevel(str, Enum):
    """Likelihood/probability levels."""
    ALMOST_CERTAIN = "Almost Certain"
    LIKELY = "Likely"
    POSSIBLE = "Possible"
    UNLIKELY = "Unlikely"
    RARE = "Rare"


@dataclass
class ExtractedRiskEntities:
    """Structured output for extracted risk entities."""
    risk_category: Optional[str] = None
    risk_subcategory: Optional[str] = None
    entities: List[Dict[str, Any]] = None
    assets: List[Dict[str, Any]] = None
    impact: Dict[str, Any] = None
    likelihood: Dict[str, Any] = None
    mitigation: List[Dict[str, Any]] = None
    confidence_scores: Dict[str, float] = None
    
    def __post_init__(self):
        if self.entities is None:
            self.entities = []
        if self.assets is None:
            self.assets = []
        if self.mitigation is None:
            self.mitigation = []
        if self.confidence_scores is None:
            self.confidence_scores = {}
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(asdict(self), indent=2, default=str)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


class RiskEntityExtractor:
    """
    Advanced risk entity extractor with domain-specific taxonomy.
    
    Design Decisions:
    1. Taxonomy: Based on ISO 31000, NIST, and COSO frameworks for industry alignment
    2. Multi-level extraction: Category → Subcategory → Specific entities
    3. Context-aware: Uses surrounding text for better accuracy
    4. Confidence scoring: Provides reliability metrics for each extraction
    5. Structured output: JSON format for easy integration and validation
    """
    
    def __init__(self):
        """Initialize extractor with domain taxonomy."""
        self._initialize_taxonomy()
        self._initialize_patterns()
    
    def _initialize_taxonomy(self):
        """Initialize domain-specific risk taxonomy."""
        # Risk Category Taxonomy (ISO 31000 aligned)
        self.risk_categories = {
            RiskCategory.CYBER: {
                'keywords': [
                    'cyber', 'cybersecurity', 'data breach', 'hack', 'hacking', 'malware',
                    'ransomware', 'phishing', 'ddos', 'vulnerability', 'exploit', 'attack',
                    'security incident', 'unauthorized access', 'data leak', 'information security',
                    'network security', 'endpoint security', 'cloud security'
                ],
                'subcategories': [
                    'Data Breach', 'Malware Attack', 'DDoS Attack', 'Phishing',
                    'Insider Threat', 'Vulnerability Exploitation', 'Account Compromise',
                    'Advanced Persistent Threat (APT)', 'Social Engineering'
                ],
                'asset_types': ['database', 'server', 'network', 'application', 'endpoint', 'cloud']
            },
            RiskCategory.FINANCIAL: {
                'keywords': [
                    'financial', 'revenue', 'profit', 'loss', 'cost', 'budget', 'market',
                    'investment', 'currency', 'exchange rate', 'liquidity', 'credit', 'debt',
                    'cash flow', 'financial loss', 'market volatility', 'currency risk'
                ],
                'subcategories': [
                    'Market Risk', 'Credit Risk', 'Liquidity Risk', 'Currency Risk',
                    'Interest Rate Risk', 'Operational Financial Risk', 'Counterparty Risk'
                ],
                'asset_types': ['financial system', 'trading platform', 'payment system', 'bank account']
            },
            RiskCategory.OPERATIONAL: {
                'keywords': [
                    'operational', 'process', 'system failure', 'downtime', 'outage',
                    'disruption', 'service interruption', 'infrastructure', 'supply chain',
                    'vendor', 'third party', 'business continuity', 'disaster recovery'
                ],
                'subcategories': [
                    'System Failure', 'Process Failure', 'Supply Chain Risk',
                    'Vendor Risk', 'Infrastructure Risk', 'Business Continuity Risk'
                ],
                'asset_types': ['infrastructure', 'system', 'process', 'supply chain', 'vendor']
            },
            RiskCategory.COMPLIANCE: {
                'keywords': [
                    'compliance', 'regulation', 'regulatory', 'audit', 'violation',
                    'penalty', 'fine', 'legal', 'lawsuit', 'litigation', 'gdpr', 'hipaa',
                    'sox', 'pci', 'pci-dss', 'regulatory compliance', 'audit finding'
                ],
                'subcategories': [
                    'Regulatory Violation', 'Audit Finding', 'Legal Risk',
                    'Privacy Violation', 'Data Protection Violation', 'Industry Regulation'
                ],
                'asset_types': ['data', 'process', 'system', 'documentation']
            },
            RiskCategory.REPUTATIONAL: {
                'keywords': [
                    'reputation', 'brand', 'public', 'media', 'publicity', 'customer trust',
                    'stakeholder', 'perception', 'brand damage', 'public relations', 'pr crisis'
                ],
                'subcategories': [
                    'Brand Damage', 'Public Relations Crisis', 'Stakeholder Confidence Loss',
                    'Media Scandal', 'Social Media Crisis'
                ],
                'asset_types': ['brand', 'reputation', 'customer relationship', 'stakeholder relationship']
            },
            RiskCategory.STRATEGIC: {
                'keywords': [
                    'strategic', 'competitive', 'market position', 'business model',
                    'innovation', 'disruption', 'technology shift', 'competitive advantage',
                    'market share', 'business strategy'
                ],
                'subcategories': [
                    'Competitive Risk', 'Market Disruption', 'Technology Obsolescence',
                    'Business Model Risk', 'Innovation Risk'
                ],
                'asset_types': ['market position', 'business model', 'competitive advantage']
            }
        }
        
        # Entity/Asset Taxonomy
        self.entity_types = {
            'system': ['system', 'application', 'platform', 'software', 'service'],
            'infrastructure': ['server', 'database', 'network', 'cloud', 'infrastructure', 'datacenter'],
            'data': ['data', 'information', 'records', 'files', 'database', 'dataset'],
            'process': ['process', 'procedure', 'workflow', 'operation'],
            'person': ['employee', 'user', 'customer', 'stakeholder', 'personnel'],
            'organization': ['company', 'organization', 'department', 'team', 'vendor'],
            'financial': ['account', 'payment', 'transaction', 'revenue', 'asset'],
            'physical': ['facility', 'building', 'equipment', 'hardware']
        }
        
        # Impact Indicators
        self.impact_indicators = {
            ImpactLevel.CRITICAL: {
                'keywords': ['critical', 'catastrophic', 'devastating', 'complete', 'total', 'entire', 'all'],
                'financial_patterns': [r'\$[\d,]+[Mm]', r'loss.*\$[\d,]+[Mm]', r'cost.*\$[\d,]+[Mm]'],
                'magnitude_keywords': ['complete', 'total', 'entire', 'all', '100%', 'full']
            },
            ImpactLevel.HIGH: {
                'keywords': ['high', 'significant', 'major', 'substantial', 'considerable', 'serious'],
                'financial_patterns': [r'\$[\d,]+[Kk]', r'loss.*\$[\d,]+[Kk]'],
                'magnitude_keywords': ['significant', 'major', 'substantial', 'large']
            },
            ImpactLevel.MEDIUM: {
                'keywords': ['medium', 'moderate', 'modest', 'some', 'partial'],
                'financial_patterns': [r'\$[\d,]+'],
                'magnitude_keywords': ['moderate', 'modest', 'some', 'partial']
            },
            ImpactLevel.LOW: {
                'keywords': ['low', 'minor', 'negligible', 'minimal', 'small', 'limited'],
                'financial_patterns': [],
                'magnitude_keywords': ['minor', 'minimal', 'small', 'limited']
            }
        }
        
        # Likelihood Indicators
        self.likelihood_indicators = {
            LikelihoodLevel.ALMOST_CERTAIN: {
                'keywords': ['certain', 'guaranteed', 'inevitable', 'will happen', 'definite', 'sure'],
                'probability_patterns': [r'[89]\d%', r'100%', r'certain', r'guaranteed']
            },
            LikelihoodLevel.LIKELY: {
                'keywords': ['likely', 'probable', 'expected', 'imminent', 'soon', 'probably'],
                'probability_patterns': [r'[56]\d%', r'[67]\d%', r'likely', r'probable']
            },
            LikelihoodLevel.POSSIBLE: {
                'keywords': ['possible', 'potential', 'may', 'might', 'could', 'chance'],
                'probability_patterns': [r'[234]\d%', r'possible', r'potential']
            },
            LikelihoodLevel.UNLIKELY: {
                'keywords': ['unlikely', 'improbable', 'doubtful', 'rarely'],
                'probability_patterns': [r'[01]\d%', r'unlikely', r'improbable']
            },
            LikelihoodLevel.RARE: {
                'keywords': ['rare', 'remote', 'slight', 'minimal chance', 'unlikely'],
                'probability_patterns': [r'[0-5]%', r'rare', r'remote']
            }
        }
        
        # Mitigation Indicators
        self.mitigation_keywords = [
            'mitigation', 'control', 'prevent', 'reduce', 'minimize', 'address',
            'implement', 'deploy', 'establish', 'enhance', 'improve', 'strengthen',
            'monitoring', 'detection', 'response', 'backup', 'redundancy', 'security',
            'encryption', 'authentication', 'access control', 'firewall', 'patch',
            'update', 'training', 'awareness', 'policy', 'procedure', 'process'
        ]
    
    def _initialize_patterns(self):
        """Initialize regex patterns for extraction."""
        # Financial amount patterns
        self.financial_patterns = [
            r'\$[\d,]+(?:\.\d{2})?[MmBbKk]?',  # Currency with magnitude
            r'[\d,]+(?:\.\d{2})?\s*(?:dollars?|USD|EUR|GBP)',  # Written currency
            r'loss.*?\$?[\d,]+',  # Loss amounts
            r'cost.*?\$?[\d,]+',  # Cost amounts
            r'revenue.*?\$?[\d,]+',  # Revenue amounts
        ]
        
        # Percentage patterns
        self.percentage_patterns = [
            r'\d+%',  # Simple percentage
            r'\d+\s*percent',  # Written percentage
            r'probability.*?\d+%',  # Probability percentage
        ]
        
        # Date/time patterns
        self.temporal_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # ISO date
            r'\d{1,2}/\d{1,2}/\d{4}',  # US date
            r'(?:within|in|by|before|after)\s+\d+\s+(?:days?|weeks?|months?|years?)',  # Relative time
        ]
    
    def extract_risk_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract risk entities from unstructured text.
        
        Args:
            text: Unstructured text input
            
        Returns:
            Structured JSON with extracted entities:
            {
                "risk_category": str,
                "risk_subcategory": str,
                "entities": [...],
                "assets": [...],
                "impact": {...},
                "likelihood": {...},
                "mitigation": [...],
                "confidence_scores": {...}
            }
        """
        if not text or not text.strip():
            return ExtractedRiskEntities().to_dict()
        
        text_lower = text.lower()
        result = ExtractedRiskEntities()
        
        # Extract risk category
        category_result = self._extract_risk_category(text, text_lower)
        result.risk_category = category_result['category']
        result.risk_subcategory = category_result['subcategory']
        result.confidence_scores['risk_category'] = category_result['confidence']
        
        # Extract entities and assets
        entities_result = self._extract_entities_and_assets(text, text_lower, category_result['category'])
        result.entities = entities_result['entities']
        result.assets = entities_result['assets']
        result.confidence_scores['entities'] = entities_result['confidence']
        
        # Extract impact
        impact_result = self._extract_impact(text, text_lower)
        result.impact = impact_result
        result.confidence_scores['impact'] = impact_result.get('confidence', 0.0)
        
        # Extract likelihood
        likelihood_result = self._extract_likelihood(text, text_lower)
        result.likelihood = likelihood_result
        result.confidence_scores['likelihood'] = likelihood_result.get('confidence', 0.0)
        
        # Extract mitigation
        mitigation_result = self._extract_mitigation(text, text_lower)
        result.mitigation = mitigation_result['mitigations']
        result.confidence_scores['mitigation'] = mitigation_result['confidence']
        
        return result.to_dict()
    
    def _extract_risk_category(self, text: str, text_lower: str) -> Dict[str, Any]:
        """Extract risk category and subcategory."""
        category_scores = {}
        
        for category, info in self.risk_categories.items():
            score = sum(1 for keyword in info['keywords'] if keyword in text_lower)
            category_scores[category.value] = score
        
        if not category_scores or max(category_scores.values()) == 0:
            return {
                'category': None,
                'subcategory': None,
                'confidence': 0.0
            }
        
        # Get primary category
        primary_category = max(category_scores.items(), key=lambda x: x[1])[0]
        max_score = category_scores[primary_category]
        total_keywords = sum(len(info['keywords']) for info in self.risk_categories.values())
        confidence = min(1.0, max_score / max(10, total_keywords / len(self.risk_categories)))
        
        # Get subcategory
        category_enum = RiskCategory(primary_category)
        subcategory = None
        if category_enum in self.risk_categories:
            subcategory_scores = {}
            for subcat in self.risk_categories[category_enum]['subcategories']:
                score = sum(1 for word in subcat.lower().split() if word in text_lower)
                subcategory_scores[subcat] = score
            
            if subcategory_scores and max(subcategory_scores.values()) > 0:
                subcategory = max(subcategory_scores.items(), key=lambda x: x[1])[0]
        
        return {
            'category': primary_category,
            'subcategory': subcategory,
            'confidence': confidence
        }
    
    def _extract_entities_and_assets(
        self,
        text: str,
        text_lower: str,
        category: Optional[str]
    ) -> Dict[str, Any]:
        """Extract entities and assets from text."""
        entities = []
        assets = []
        
        # Extract based on entity types
        for entity_type, keywords in self.entity_types.items():
            for keyword in keywords:
                pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)
                for match in pattern.finditer(text):
                    # Extract context
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    context = text[start:end].strip()
                    
                    # Try to extract the full entity name
                    entity_name = self._extract_entity_name(text, match.start(), match.end())
                    
                    entity_info = {
                        'type': entity_type,
                        'name': entity_name,
                        'text': context,
                        'position': {'start': match.start(), 'end': match.end()},
                        'confidence': 0.7
                    }
                    
                    # Determine if it's an asset based on category
                    if category and self._is_asset(entity_type, category):
                        assets.append(entity_info)
                    else:
                        entities.append(entity_info)
        
        # Remove duplicates
        entities = self._deduplicate_entities(entities)
        assets = self._deduplicate_entities(assets)
        
        confidence = 0.8 if entities or assets else 0.0
        
        return {
            'entities': entities[:10],  # Limit to top 10
            'assets': assets[:10],
            'confidence': confidence
        }
    
    def _extract_entity_name(self, text: str, start: int, end: int) -> str:
        """Extract full entity name from context."""
        # Look for noun phrases before and after the match
        context_start = max(0, start - 50)
        context_end = min(len(text), end + 50)
        context = text[context_start:context_end]
        
        # Try to find capitalized phrases (likely proper nouns)
        pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        matches = re.findall(pattern, context)
        
        if matches:
            # Return the longest match (likely the full name)
            return max(matches, key=len)
        
        return text[start:end]
    
    def _is_asset(self, entity_type: str, category: str) -> bool:
        """Determine if entity is an asset based on category."""
        asset_types = ['system', 'infrastructure', 'data', 'financial', 'physical']
        return entity_type in asset_types
    
    def _deduplicate_entities(self, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate entities."""
        seen = set()
        unique = []
        for entity in entities:
            key = (entity['type'], entity['name'])
            if key not in seen:
                seen.add(key)
                unique.append(entity)
        return unique
    
    def _extract_impact(self, text: str, text_lower: str) -> Dict[str, Any]:
        """Extract impact information."""
        impact_level = None
        impact_score = 0.0
        financial_impact = None
        description = None
        confidence = 0.0
        
        # Determine impact level
        level_scores = {}
        for level, indicators in self.impact_indicators.items():
            score = sum(1 for keyword in indicators['keywords'] if keyword in text_lower)
            
            # Check financial patterns
            for pattern in indicators['financial_patterns']:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 2
            
            level_scores[level.value] = score
        
        if level_scores and max(level_scores.values()) > 0:
            impact_level = max(level_scores.items(), key=lambda x: x[1])[0]
            impact_score = self._level_to_score(impact_level)
            confidence = min(1.0, max(level_scores.values()) / 5.0)
        
        # Extract financial impact
        for pattern in self.financial_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                financial_impact = match.group()
                break
        
        # Extract impact description
        impact_sentences = self._extract_impact_sentences(text, text_lower)
        if impact_sentences:
            description = ' '.join(impact_sentences[:2])  # Top 2 sentences
        
        return {
            'level': impact_level,
            'score': impact_score,
            'financial_impact': financial_impact,
            'description': description,
            'confidence': confidence
        }
    
    def _extract_impact_sentences(self, text: str, text_lower: str) -> List[str]:
        """Extract sentences describing impact."""
        sentences = re.split(r'[.!?]+', text)
        impact_keywords = ['impact', 'affect', 'damage', 'loss', 'disruption', 'failure']
        
        impact_sentences = []
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in impact_keywords):
                impact_sentences.append(sentence.strip())
        
        return impact_sentences
    
    def _extract_likelihood(self, text: str, text_lower: str) -> Dict[str, Any]:
        """Extract likelihood/probability information."""
        likelihood_level = None
        probability = None
        description = None
        confidence = 0.0
        
        # Determine likelihood level
        level_scores = {}
        for level, indicators in self.likelihood_indicators.items():
            score = sum(1 for keyword in indicators['keywords'] if keyword in text_lower)
            
            # Check probability patterns
            for pattern in indicators['probability_patterns']:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 2
                    # Extract probability value
                    match = re.search(r'(\d+)%', text, re.IGNORECASE)
                    if match:
                        probability = int(match.group(1))
            
            level_scores[level.value] = score
        
        if level_scores and max(level_scores.values()) > 0:
            likelihood_level = max(level_scores.items(), key=lambda x: x[1])[0]
            confidence = min(1.0, max(level_scores.values()) / 5.0)
        
        # Extract likelihood description
        likelihood_sentences = self._extract_likelihood_sentences(text, text_lower)
        if likelihood_sentences:
            description = ' '.join(likelihood_sentences[:2])
        
        return {
            'level': likelihood_level,
            'probability': probability,
            'description': description,
            'confidence': confidence
        }
    
    def _extract_likelihood_sentences(self, text: str, text_lower: str) -> List[str]:
        """Extract sentences describing likelihood."""
        sentences = re.split(r'[.!?]+', text)
        likelihood_keywords = ['likely', 'probability', 'chance', 'risk', 'may', 'might', 'could']
        
        likelihood_sentences = []
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in likelihood_keywords):
                likelihood_sentences.append(sentence.strip())
        
        return likelihood_sentences
    
    def _extract_mitigation(self, text: str, text_lower: str) -> Dict[str, Any]:
        """Extract mitigation strategies and controls."""
        mitigations = []
        
        # Find sentences with mitigation keywords
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in self.mitigation_keywords):
                # Extract mitigation action
                mitigation_type = self._classify_mitigation_type(sentence_lower)
                
                mitigation = {
                    'text': sentence.strip(),
                    'type': mitigation_type,
                    'confidence': 0.7
                }
                mitigations.append(mitigation)
        
        confidence = 0.8 if mitigations else 0.0
        
        return {
            'mitigations': mitigations[:5],  # Top 5 mitigations
            'confidence': confidence
        }
    
    def _classify_mitigation_type(self, sentence: str) -> str:
        """Classify mitigation type."""
        if any(word in sentence for word in ['prevent', 'block', 'stop', 'avoid']):
            return 'Prevention'
        elif any(word in sentence for word in ['detect', 'monitor', 'identify', 'alert']):
            return 'Detection'
        elif any(word in sentence for word in ['respond', 'recover', 'restore', 'backup']):
            return 'Response/Recovery'
        elif any(word in sentence for word in ['control', 'limit', 'reduce', 'minimize']):
            return 'Control'
        elif any(word in sentence for word in ['training', 'awareness', 'education']):
            return 'Training'
        else:
            return 'General'
    
    def _level_to_score(self, level: str) -> float:
        """Convert impact/likelihood level to numeric score."""
        level_scores = {
            ImpactLevel.CRITICAL.value: 10.0,
            ImpactLevel.HIGH.value: 7.5,
            ImpactLevel.MEDIUM.value: 5.0,
            ImpactLevel.LOW.value: 2.5,
            ImpactLevel.NEGLIGIBLE.value: 1.0
        }
        return level_scores.get(level, 5.0)


def extract_risk_entities(text: str) -> str:
    """
    Main function to extract risk entities from unstructured text.
    
    Args:
        text: Unstructured text input
        
    Returns:
        JSON string with extracted entities:
        {
            "risk_category": str,
            "risk_subcategory": str,
            "entities": [...],
            "assets": [...],
            "impact": {...},
            "likelihood": {...},
            "mitigation": [...],
            "confidence_scores": {...}
        }
    """
    extractor = RiskEntityExtractor()
    result = extractor.extract_risk_entities(text)
    return json.dumps(result, indent=2, default=str)
