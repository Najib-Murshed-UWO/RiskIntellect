"""Insights generation module for recommendations and causal reasoning."""
from typing import List, Dict, Any
from app.models.schemas import Recommendation, CausalLink, RiskInsight


class InsightsGenerator:
    """Generates actionable insights, recommendations, and causal analysis."""
    
    def __init__(self):
        # Recommendation templates by category
        self.recommendation_templates = {
            'Cyber': [
                {
                    'title': 'Implement Enhanced Security Monitoring',
                    'description': 'Deploy advanced threat detection and monitoring systems to identify and respond to security incidents in real-time.',
                    'category': 'Security Controls',
                    'priority': 'High'
                },
                {
                    'title': 'Conduct Security Awareness Training',
                    'description': 'Provide regular security training to employees to reduce human error and phishing susceptibility.',
                    'category': 'Training',
                    'priority': 'Medium'
                },
                {
                    'title': 'Implement Multi-Factor Authentication',
                    'description': 'Enforce MFA across all critical systems and applications to prevent unauthorized access.',
                    'category': 'Access Control',
                    'priority': 'High'
                }
            ],
            'Financial': [
                {
                    'title': 'Establish Risk Limits and Controls',
                    'description': 'Implement financial risk limits and automated controls to prevent excessive exposure.',
                    'category': 'Risk Management',
                    'priority': 'High'
                },
                {
                    'title': 'Diversify Investment Portfolio',
                    'description': 'Reduce concentration risk by diversifying investments across different asset classes and markets.',
                    'category': 'Portfolio Management',
                    'priority': 'Medium'
                },
                {
                    'title': 'Implement Real-time Financial Monitoring',
                    'description': 'Deploy real-time monitoring and alerting systems for financial metrics and thresholds.',
                    'category': 'Monitoring',
                    'priority': 'High'
                }
            ],
            'Operational': [
                {
                    'title': 'Implement Redundancy and Backup Systems',
                    'description': 'Deploy redundant systems and comprehensive backup solutions to ensure business continuity.',
                    'category': 'Business Continuity',
                    'priority': 'High'
                },
                {
                    'title': 'Establish Incident Response Procedures',
                    'description': 'Develop and regularly test incident response procedures to minimize downtime and impact.',
                    'category': 'Process Improvement',
                    'priority': 'High'
                },
                {
                    'title': 'Conduct Regular System Health Checks',
                    'description': 'Implement automated health monitoring and regular maintenance schedules.',
                    'category': 'Maintenance',
                    'priority': 'Medium'
                }
            ],
            'Compliance': [
                {
                    'title': 'Conduct Compliance Audit',
                    'description': 'Perform comprehensive compliance audit to identify gaps and violations.',
                    'category': 'Audit',
                    'priority': 'High'
                },
                {
                    'title': 'Update Policies and Procedures',
                    'description': 'Review and update organizational policies to ensure alignment with current regulations.',
                    'category': 'Governance',
                    'priority': 'High'
                },
                {
                    'title': 'Implement Compliance Monitoring',
                    'description': 'Deploy automated compliance monitoring and reporting systems.',
                    'category': 'Monitoring',
                    'priority': 'Medium'
                }
            ]
        }
    
    def generate_recommendations(self, classification: Any, severity: Any, 
                                text: str) -> List[Recommendation]:
        """Generate recommendations based on risk analysis.
        
        Args:
            classification: RiskClassification object
            severity: SeverityScore object
            text: Source text
            
        Returns:
            List of Recommendation objects
        """
        recommendations = []
        category = classification.category
        
        # Get category-specific recommendations
        if category in self.recommendation_templates:
            templates = self.recommendation_templates[category]
            
            # Select recommendations based on severity
            num_recommendations = 2 if severity.overall_score >= 7.0 else 1
            
            for template in templates[:num_recommendations]:
                # Adjust priority based on severity
                priority = template['priority']
                if severity.overall_score >= 8.0:
                    priority = 'High'
                elif severity.overall_score >= 5.0:
                    priority = 'Medium'
                else:
                    priority = 'Low'
                
                recommendations.append(Recommendation(
                    title=template['title'],
                    description=template['description'],
                    priority=priority,
                    category=template['category'],
                    estimated_impact=self._estimate_impact(severity, template['category'])
                ))
        
        # Add general recommendations
        if severity.overall_score >= 8.0:
            recommendations.append(Recommendation(
                title='Immediate Risk Mitigation Required',
                description='This risk requires immediate attention and mitigation actions due to high severity score.',
                priority='High',
                category='Emergency Response',
                estimated_impact='High - Immediate action can prevent significant losses'
            ))
        
        return recommendations
    
    def generate_causal_links(self, risk_id: str, classification: Any, 
                             entities: List[Any], all_risks: List[RiskInsight] = None) -> List[CausalLink]:
        """Generate causal relationships between risks.
        
        Args:
            risk_id: Current risk ID
            classification: RiskClassification object
            entities: Extracted entities
            all_risks: List of all analyzed risks (for cross-risk analysis)
            
        Returns:
            List of CausalLink objects
        """
        causal_links = []
        
        # Generate internal causal links based on entities
        entity_types = [e.entity_type for e in entities] if entities else []
        
        # Common causal patterns
        if 'vulnerability' in entity_types and 'threat' in entity_types:
            causal_links.append(CausalLink(
                source_risk=risk_id,
                target_risk=f"{risk_id}_exploitation",
                relationship='triggers',
                strength=0.8
            ))
        
        if 'asset' in entity_types and 'impact' in entity_types:
            causal_links.append(CausalLink(
                source_risk=risk_id,
                target_risk=f"{risk_id}_business_impact",
                relationship='causes',
                strength=0.7
            ))
        
        # Category-specific causal patterns
        if classification.category == 'Cyber':
            causal_links.append(CausalLink(
                source_risk=risk_id,
                target_risk=f"{risk_id}_data_loss",
                relationship='may_lead_to',
                strength=0.6
            ))
            causal_links.append(CausalLink(
                source_risk=risk_id,
                target_risk=f"{risk_id}_reputational_damage",
                relationship='may_lead_to',
                strength=0.5
            ))
        
        elif classification.category == 'Financial':
            causal_links.append(CausalLink(
                source_risk=risk_id,
                target_risk=f"{risk_id}_operational_impact",
                relationship='impacts',
                strength=0.6
            ))
        
        # Cross-risk analysis if other risks are provided
        if all_risks:
            for other_risk in all_risks:
                if other_risk.risk_id != risk_id:
                    # Check for potential relationships
                    if self._are_related(classification, other_risk.classification):
                        causal_links.append(CausalLink(
                            source_risk=risk_id,
                            target_risk=other_risk.risk_id,
                            relationship='correlates_with',
                            strength=0.4
                        ))
        
        return causal_links
    
    def _are_related(self, classification1: Any, classification2: Any) -> bool:
        """Check if two risks are related."""
        # Same category
        if classification1.category == classification2.category:
            return True
        
        # Related categories
        related_pairs = [
            ('Cyber', 'Compliance'),
            ('Financial', 'Operational'),
            ('Operational', 'Reputational')
        ]
        
        pair = (classification1.category, classification2.category)
        return pair in related_pairs or (pair[1], pair[0]) in related_pairs
    
    def _estimate_impact(self, severity: Any, category: str) -> str:
        """Estimate impact of implementing a recommendation."""
        if severity.overall_score >= 8.0:
            return f'High - Can reduce risk score by {severity.overall_score * 0.3:.1f} points'
        elif severity.overall_score >= 5.0:
            return f'Medium - Can reduce risk score by {severity.overall_score * 0.2:.1f} points'
        else:
            return f'Low - Can reduce risk score by {severity.overall_score * 0.1:.1f} points'
