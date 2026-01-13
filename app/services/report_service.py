"""Service for PDF report generation."""
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime
from app.schemas.analysis import AnalysisResponse
from app.reports.comprehensive_pdf_generator import ComprehensivePDFGenerator


class ReportService:
    """Handles PDF report generation."""
    
    def __init__(self):
        """Initialize report service."""
        self.reports_dir = Path("reports")
        self.reports_dir.mkdir(exist_ok=True)
        self.pdf_generator = ComprehensivePDFGenerator()
    
    async def generate_pdf_report(
        self,
        analysis: AnalysisResponse,
        output_path: Optional[Path] = None,
        include_charts: bool = True
    ) -> Path:
        """Generate comprehensive PDF report from analysis.
        
        Args:
            analysis: Analysis response data
            output_path: Optional output path
            include_charts: Whether to include chart placeholders
            
        Returns:
            Path to generated PDF file
        """
        if not output_path:
            output_path = self.reports_dir / f"report_{analysis.analysis_id}.pdf"
        
        # Convert AnalysisResponse to risk_data format
        risk_data = self._convert_analysis_to_risk_data(analysis)
        
        # Generate comprehensive PDF
        result_path = self.pdf_generator.generate_comprehensive_report(
            risk_data,
            str(output_path),
            include_charts=include_charts
        )
        
        return Path(result_path)
    
    async def generate_comprehensive_report(
        self,
        risk_data: Dict[str, Any],
        output_path: Optional[Path] = None,
        include_charts: bool = True
    ) -> Path:
        """Generate comprehensive PDF report from risk data dictionary.
        
        Args:
            risk_data: Dictionary with risks, forecasts, graph_data, metadata
            output_path: Optional output path
            include_charts: Whether to include chart placeholders
            
        Returns:
            Path to generated PDF file
        """
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.reports_dir / f"comprehensive_report_{timestamp}.pdf"
        
        result_path = self.pdf_generator.generate_comprehensive_report(
            risk_data,
            str(output_path),
            include_charts=include_charts
        )
        
        return Path(result_path)
    
    async def generate_summary_report(
        self,
        analyses: List[AnalysisResponse],
        output_path: Optional[Path] = None
    ) -> Path:
        """Generate summary report for multiple analyses.
        
        Args:
            analyses: List of analysis responses
            output_path: Optional output path
            
        Returns:
            Path to generated PDF file
        """
        if not output_path:
            output_path = self.reports_dir / "summary_report.pdf"
        
        # Aggregate risks from all analyses
        all_risks = []
        for analysis in analyses:
            risk_data = self._convert_analysis_to_risk_data(analysis)
            all_risks.extend(risk_data.get('risks', []))
        
        # Create aggregated risk data
        aggregated_data = {
            'metadata': {
                'organization': 'Multi-Analysis Summary',
                'report_period': 'Aggregated Report',
                'total_analyses': len(analyses)
            },
            'risks': all_risks
        }
        
        result_path = self.pdf_generator.generate_comprehensive_report(
            aggregated_data,
            str(output_path),
            include_charts=True
        )
        
        return Path(result_path)
    
    def _convert_analysis_to_risk_data(self, analysis: AnalysisResponse) -> Dict[str, Any]:
        """Convert AnalysisResponse to risk_data format for PDF generator."""
        risks = []
        
        # Convert analysis results to risk format
        if hasattr(analysis, 'risk_score') and analysis.risk_score:
            risk = {
                'risk_id': analysis.analysis_id,
                'name': getattr(analysis, 'risk_name', 'Risk Analysis'),
                'category': getattr(analysis, 'category', 'Unknown'),
                'severity_score': analysis.risk_score.severity_score if hasattr(analysis.risk_score, 'severity_score') else 0.0,
                'impact_score': analysis.risk_score.impact_rating if hasattr(analysis.risk_score, 'impact_rating') else 0.0,
                'likelihood_score': analysis.risk_score.likelihood_probability * 100 if hasattr(analysis.risk_score, 'likelihood_probability') else 0.0,
                'description': getattr(analysis, 'source_text', ''),
                'recommendations': []
            }
            
            # Add recommendations if available
            if hasattr(analysis, 'recommendations') and analysis.recommendations:
                for rec in analysis.recommendations:
                    risk['recommendations'].append({
                        'title': getattr(rec, 'title', 'Recommendation'),
                        'description': getattr(rec, 'description', ''),
                        'priority': getattr(rec, 'priority', 'Medium'),
                        'estimated_impact': getattr(rec, 'estimated_impact', '')
                    })
            
            risks.append(risk)
        
        # Extract graph data if available
        graph_data = None
        if hasattr(analysis, 'graph_data') and analysis.graph_data:
            graph_data = {
                'nodes': [
                    {
                        'id': node.id,
                        'type': node.type,
                        'label': node.label,
                        'properties': node.properties if hasattr(node, 'properties') else {}
                    }
                    for node in analysis.graph_data.nodes
                ] if hasattr(analysis.graph_data, 'nodes') else [],
                'edges': [
                    {
                        'source': edge.source,
                        'target': edge.target,
                        'relationship': edge.relationship,
                        'severity': edge.severity if hasattr(edge, 'severity') else None,
                        'likelihood': edge.likelihood if hasattr(edge, 'likelihood') else None
                    }
                    for edge in analysis.graph_data.edges
                ] if hasattr(analysis.graph_data, 'edges') else [],
                'statistics': {}
            }
        
        return {
            'metadata': {
                'organization': getattr(analysis, 'organization', 'RiskIntellect'),
                'report_period': datetime.now().strftime('%B %Y'),
                'analysis_id': analysis.analysis_id
            },
            'risks': risks,
            'graph_data': graph_data
        }
