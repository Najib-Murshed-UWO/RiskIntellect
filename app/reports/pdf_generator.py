"""PDF report generation module."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfgen import canvas
from typing import List, Dict, Any
from datetime import datetime
import json
from app.models.schemas import RiskInsight


class PDFReportGenerator:
    """Generates PDF reports from risk insights."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=1  # Center
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,
            spaceBefore=8
        ))
    
    def generate_report(self, risk_insights: List[RiskInsight], 
                       output_path: str, include_recommendations: bool = True,
                       include_causal_analysis: bool = True):
        """Generate PDF report from risk insights.
        
        Args:
            risk_insights: List of RiskInsight objects
            output_path: Path to save PDF
            include_recommendations: Whether to include recommendations
            include_causal_analysis: Whether to include causal analysis
        """
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        
        # Title page
        story.append(Paragraph("RiskIntellect", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph("Risk Analysis Report", self.styles['Heading2']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                             self.styles['Normal']))
        story.append(Paragraph(f"Total Risks Analyzed: {len(risk_insights)}", 
                             self.styles['Normal']))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        story.append(self._generate_executive_summary(risk_insights))
        story.append(PageBreak())
        
        # Individual Risk Details
        for i, insight in enumerate(risk_insights, 1):
            story.append(Paragraph(f"Risk {i}: {insight.risk_id}", 
                                 self.styles['RiskHeader']))
            story.append(self._generate_risk_details(insight, include_recommendations, 
                                                   include_causal_analysis))
            if i < len(risk_insights):
                story.append(PageBreak())
        
        doc.build(story)
    
    def _generate_executive_summary(self, risk_insights: List[RiskInsight]) -> List:
        """Generate executive summary section."""
        elements = []
        
        # Calculate statistics
        total_risks = len(risk_insights)
        high_severity = sum(1 for r in risk_insights if r.severity.overall_score >= 7.0)
        categories = {}
        for r in risk_insights:
            cat = r.classification.category
            categories[cat] = categories.get(cat, 0) + 1
        
        # Summary table
        data = [
            ['Metric', 'Value'],
            ['Total Risks', str(total_risks)],
            ['High Severity Risks', str(high_severity)],
            ['Average Severity Score', 
             f"{sum(r.severity.overall_score for r in risk_insights) / total_risks:.2f}"],
        ]
        
        for cat, count in categories.items():
            data.append([f'{cat} Risks', str(count)])
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _generate_risk_details(self, insight: RiskInsight, 
                              include_recommendations: bool,
                              include_causal_analysis: bool) -> List:
        """Generate detailed risk information."""
        elements = []
        
        # Classification
        elements.append(Paragraph("<b>Classification</b>", self.styles['Normal']))
        elements.append(Paragraph(f"Category: {insight.classification.category}", 
                                self.styles['Normal']))
        if insight.classification.subcategory:
            elements.append(Paragraph(f"Subcategory: {insight.classification.subcategory}", 
                                    self.styles['Normal']))
        elements.append(Paragraph(f"Risk Type: {insight.classification.risk_type}", 
                                self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Severity
        elements.append(Paragraph("<b>Severity Scores</b>", self.styles['Normal']))
        severity_data = [
            ['Metric', 'Score'],
            ['Overall Score', f"{insight.severity.overall_score:.2f}/10.0"],
            ['Impact Score', f"{insight.severity.impact_score:.2f}/10.0"],
            ['Likelihood Score', f"{insight.severity.likelihood_score:.2f}/10.0"],
            ['Urgency Score', f"{insight.severity.urgency_score:.2f}/10.0"],
        ]
        
        severity_table = Table(severity_data, colWidths=[2*inch, 1.5*inch])
        severity_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(severity_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # Source Text
        elements.append(Paragraph("<b>Source Text</b>", self.styles['Normal']))
        elements.append(Paragraph(insight.source_text[:500] + 
                                ("..." if len(insight.source_text) > 500 else ""), 
                                self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Recommendations
        if include_recommendations and insight.recommendations:
            elements.append(Paragraph("<b>Recommendations</b>", self.styles['Normal']))
            for rec in insight.recommendations:
                elements.append(Paragraph(f"• <b>{rec.title}</b> ({rec.priority} Priority)", 
                                       self.styles['Normal']))
                elements.append(Paragraph(f"  {rec.description}", self.styles['Normal']))
                elements.append(Paragraph(f"  Estimated Impact: {rec.estimated_impact}", 
                                        self.styles['Normal']))
                elements.append(Spacer(1, 0.05*inch))
            elements.append(Spacer(1, 0.1*inch))
        
        # Causal Analysis
        if include_causal_analysis and insight.causal_links:
            elements.append(Paragraph("<b>Causal Relationships</b>", self.styles['Normal']))
            for link in insight.causal_links:
                elements.append(Paragraph(
                    f"• {link.source_risk} <b>{link.relationship}</b> {link.target_risk} "
                    f"(Strength: {link.strength:.2f})",
                    self.styles['Normal']
                ))
        
        return elements
