"""Comprehensive PDF report generator with all required sections."""
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, 
    PageBreak, Image, KeepTogether, PageBreakIfNeeded
)
from reportlab.graphics.shapes import Drawing, Rect, Line, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics import renderPDF
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import json
import os


class ComprehensivePDFGenerator:
    """
    Comprehensive PDF report generator for RiskIntellect.
    
    Generates PDF reports with:
    - Executive Summary
    - Risk Matrix
    - Top 10 Risks
    - Forecast Trends
    - Recommendations
    - Risk Graph Snapshot
    """
    
    def __init__(self):
        """Initialize PDF generator."""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.charts_dir = Path("reports/charts")
        self.charts_dir.mkdir(parents=True, exist_ok=True)
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=20,
            alignment=1,  # Center
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # Subsection header
        self.styles.add(ParagraphStyle(
            name='SubsectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Highlight style
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#e74c3c'),
            fontName='Helvetica-Bold'
        ))
    
    def generate_comprehensive_report(
        self,
        risk_data: Dict[str, Any],
        output_path: str,
        include_charts: bool = True
    ) -> str:
        """
        Generate comprehensive PDF report.
        
        Args:
            risk_data: Dictionary containing:
                - risks: List of risk data
                - forecasts: Forecast data (optional)
                - graph_data: Graph data (optional)
                - metadata: Report metadata
            output_path: Path to save PDF
            include_charts: Whether to include charts
            
        Returns:
            Path to generated PDF
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        story = []
        
        # Title Page
        story.extend(self._create_title_page(risk_data.get('metadata', {})))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        story.extend(self._create_executive_summary(risk_data))
        story.append(PageBreak())
        
        # Risk Matrix
        story.append(Paragraph("Risk Matrix", self.styles['SectionHeader']))
        story.extend(self._create_risk_matrix(risk_data.get('risks', [])))
        story.append(PageBreak())
        
        # Top 10 Risks
        story.append(Paragraph("Top 10 Risks", self.styles['SectionHeader']))
        story.extend(self._create_top_risks(risk_data.get('risks', [])))
        story.append(PageBreak())
        
        # Forecast Trends
        if risk_data.get('forecasts'):
            story.append(Paragraph("Forecast Trends", self.styles['SectionHeader']))
            story.extend(self._create_forecast_trends(risk_data.get('forecasts', []), include_charts))
            story.append(PageBreak())
        
        # Recommendations
        story.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        story.extend(self._create_recommendations(risk_data.get('risks', [])))
        story.append(PageBreak())
        
        # Risk Graph Snapshot
        if risk_data.get('graph_data'):
            story.append(Paragraph("Risk Graph Snapshot", self.styles['SectionHeader']))
            story.extend(self._create_graph_snapshot(risk_data.get('graph_data', {}), include_charts))
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
        
        return output_path
    
    def _create_title_page(self, metadata: Dict[str, Any]) -> List:
        """Create title page."""
        elements = []
        
        elements.append(Spacer(1, 2*inch))
        elements.append(Paragraph("RiskIntellect", self.styles['ReportTitle']))
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph("Comprehensive Risk Analysis Report", 
                                 self.styles['Heading2']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Metadata
        elements.append(Paragraph(
            f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            self.styles['Normal']
        ))
        
        if metadata.get('organization'):
            elements.append(Paragraph(
                f"Organization: {metadata['organization']}",
                self.styles['Normal']
            ))
        
        if metadata.get('report_period'):
            elements.append(Paragraph(
                f"Report Period: {metadata['report_period']}",
                self.styles['Normal']
            ))
        
        elements.append(Spacer(1, 1*inch))
        elements.append(Paragraph(
            "Confidential - For Internal Use Only",
            self.styles['Normal']
        ))
        
        return elements
    
    def _create_executive_summary(self, risk_data: Dict[str, Any]) -> List:
        """Create executive summary section."""
        elements = []
        
        risks = risk_data.get('risks', [])
        
        # Calculate key metrics
        total_risks = len(risks)
        high_severity = sum(1 for r in risks if self._get_severity_score(r) >= 70)
        critical_risks = sum(1 for r in risks if self._get_severity_score(r) >= 85)
        
        # Calculate by category
        categories = {}
        for risk in risks:
            category = self._get_category(risk)
            categories[category] = categories.get(category, 0) + 1
        
        # Average severity
        avg_severity = sum(self._get_severity_score(r) for r in risks) / total_risks if total_risks > 0 else 0
        
        # Key findings
        elements.append(Paragraph("<b>Key Findings</b>", self.styles['SubsectionHeader']))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Risks Analyzed', str(total_risks)],
            ['Critical Risks (≥85)', str(critical_risks)],
            ['High Severity Risks (≥70)', str(high_severity)],
            ['Average Severity Score', f"{avg_severity:.1f}/100"],
        ]
        
        # Add category breakdown
        for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            summary_data.append([f'{category} Risks', str(count)])
        
        table = Table(summary_data, colWidths=[3.5*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Risk level summary
        elements.append(Paragraph("<b>Risk Level Distribution</b>", self.styles['SubsectionHeader']))
        
        risk_levels = {
            'Critical (85-100)': sum(1 for r in risks if 85 <= self._get_severity_score(r) <= 100),
            'High (70-84)': sum(1 for r in risks if 70 <= self._get_severity_score(r) < 85),
            'Medium (50-69)': sum(1 for r in risks if 50 <= self._get_severity_score(r) < 70),
            'Low (0-49)': sum(1 for r in risks if 0 <= self._get_severity_score(r) < 50),
        }
        
        level_data = [['Risk Level', 'Count', 'Percentage']]
        for level, count in risk_levels.items():
            percentage = (count / total_risks * 100) if total_risks > 0 else 0
            level_data.append([level, str(count), f"{percentage:.1f}%"])
        
        level_table = Table(level_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        level_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        
        elements.append(level_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Placeholder for summary chart
        if True:  # Always show placeholder
            elements.append(Paragraph("<b>Risk Distribution Chart</b>", self.styles['Normal']))
            elements.append(Paragraph(
                "[PLACEHOLDER: Risk distribution pie/bar chart would appear here]",
                self.styles['Normal']
            ))
            elements.append(Spacer(1, 0.2*inch))
            # Placeholder image
            placeholder_img = self._create_placeholder_image("Risk Distribution Chart", 6*inch, 3*inch)
            if placeholder_img:
                elements.append(placeholder_img)
        
        return elements
    
    def _create_risk_matrix(self, risks: List[Dict[str, Any]]) -> List:
        """Create risk matrix visualization."""
        elements = []
        
        elements.append(Paragraph(
            "The Risk Matrix shows risks plotted by Impact (vertical) and Likelihood (horizontal).",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create 5x5 risk matrix
        matrix_data = [[''] + [f'L{i}' for i in range(1, 6)]]
        
        # Initialize matrix
        matrix_counts = {}
        for i in range(1, 6):
            for j in range(1, 6):
                matrix_counts[(i, j)] = 0
        
        # Count risks in each cell
        for risk in risks:
            impact_level = self._get_impact_level(risk)
            likelihood_level = self._get_likelihood_level(risk)
            matrix_counts[(impact_level, likelihood_level)] += 1
        
        # Build matrix table
        for impact in range(5, 0, -1):  # 5 to 1 (high to low)
            row = [f'I{impact}']
            for likelihood in range(1, 6):
                count = matrix_counts.get((impact, likelihood), 0)
                row.append(str(count) if count > 0 else '')
            matrix_data.append(row)
        
        # Add header row
        matrix_data[0] = ['Impact\\Likelihood'] + [f'L{i}' for i in range(1, 6)]
        
        matrix_table = Table(matrix_data, colWidths=[1*inch] + [0.8*inch]*5)
        
        # Color coding based on risk level
        matrix_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 12),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica-Bold'),
        ])
        
        # Color cells based on risk level
        for i in range(1, len(matrix_data)):
            for j in range(1, len(matrix_data[0])):
                impact = 6 - i  # Reverse because we're going high to low
                likelihood = j
                risk_level = self._get_risk_level_from_matrix(impact, likelihood)
                
                if risk_level == 'critical':
                    matrix_style.add('BACKGROUND', (j, i), (j, i), colors.HexColor('#e74c3c'))
                    matrix_style.add('TEXTCOLOR', (j, i), (j, i), colors.white)
                elif risk_level == 'high':
                    matrix_style.add('BACKGROUND', (j, i), (j, i), colors.HexColor('#f39c12'))
                    matrix_style.add('TEXTCOLOR', (j, i), (j, i), colors.white)
                elif risk_level == 'medium':
                    matrix_style.add('BACKGROUND', (j, i), (j, i), colors.HexColor('#f1c40f'))
                else:
                    matrix_style.add('BACKGROUND', (j, i), (j, i), colors.HexColor('#2ecc71'))
                    matrix_style.add('TEXTCOLOR', (j, i), (j, i), colors.white)
        
        matrix_table.setStyle(matrix_style)
        elements.append(matrix_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Legend
        elements.append(Paragraph("<b>Legend</b>", self.styles['Normal']))
        legend_data = [
            ['Risk Level', 'Color', 'Description'],
            ['Critical', '', 'Requires immediate attention'],
            ['High', '', 'Address within 1 week'],
            ['Medium', '', 'Address within 1 month'],
            ['Low', '', 'Monitor and review']
        ]
        
        legend_table = Table(legend_data, colWidths=[1.5*inch, 0.5*inch, 3.5*inch])
        legend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ]))
        
        elements.append(legend_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Placeholder for visual matrix chart
        elements.append(Paragraph("<b>Visual Risk Matrix</b>", self.styles['Normal']))
        elements.append(Paragraph(
            "[PLACEHOLDER: Visual risk matrix chart with risk points plotted would appear here]",
            self.styles['Normal']
        ))
        placeholder_img = self._create_placeholder_image("Risk Matrix Visualization", 6*inch, 4*inch)
        if placeholder_img:
            elements.append(placeholder_img)
        
        return elements
    
    def _create_top_risks(self, risks: List[Dict[str, Any]], top_n: int = 10) -> List:
        """Create top N risks section."""
        elements = []
        
        # Sort risks by severity
        sorted_risks = sorted(
            risks,
            key=lambda r: self._get_severity_score(r),
            reverse=True
        )[:top_n]
        
        elements.append(Paragraph(
            f"Top {len(sorted_risks)} risks ranked by severity score.",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create table
        table_data = [
            ['Rank', 'Risk ID', 'Category', 'Severity', 'Impact', 'Likelihood', 'Action']
        ]
        
        for i, risk in enumerate(sorted_risks, 1):
            risk_id = self._get_risk_id(risk)
            category = self._get_category(risk)
            severity = self._get_severity_score(risk)
            impact = self._get_impact_score(risk)
            likelihood = self._get_likelihood_score(risk)
            action = self._get_recommended_action(risk)
            
            table_data.append([
                str(i),
                risk_id[:20] + '...' if len(risk_id) > 20 else risk_id,
                category,
                f"{severity:.1f}",
                f"{impact:.1f}",
                f"{likelihood:.1f}",
                action[:30] + '...' if len(action) > 30 else action
            ])
        
        table = Table(table_data, colWidths=[0.5*inch, 1.2*inch, 1*inch, 0.8*inch, 
                                              0.8*inch, 0.8*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Rank
            ('ALIGN', (3, 1), (5, -1), 'CENTER'),  # Scores
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Detailed view of top 3 risks
        elements.append(Paragraph("<b>Top 3 Risks - Detailed View</b>", self.styles['SubsectionHeader']))
        
        for i, risk in enumerate(sorted_risks[:3], 1):
            elements.append(Paragraph(f"<b>{i}. {self._get_risk_name(risk)}</b>", 
                                    self.styles['Normal']))
            elements.append(Paragraph(f"Risk ID: {self._get_risk_id(risk)}", 
                                    self.styles['Normal']))
            elements.append(Paragraph(f"Category: {self._get_category(risk)}", 
                                    self.styles['Normal']))
            elements.append(Paragraph(f"Severity: {self._get_severity_score(risk):.1f}/100", 
                                    self.styles['Normal']))
            elements.append(Paragraph(f"Impact: {self._get_impact_score(risk):.1f}/100", 
                                    self.styles['Normal']))
            elements.append(Paragraph(f"Likelihood: {self._get_likelihood_score(risk):.1f}/100", 
                                    self.styles['Normal']))
            
            description = self._get_description(risk)
            if description:
                elements.append(Paragraph(f"Description: {description[:200]}...", 
                                        self.styles['Normal']))
            
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_forecast_trends(
        self,
        forecasts: List[Dict[str, Any]],
        include_charts: bool = True
    ) -> List:
        """Create forecast trends section."""
        elements = []
        
        elements.append(Paragraph(
            "Forecast trends show predicted risk metrics over time.",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Forecast summary table
        forecast_data = [['Metric', 'Current', '30-Day Forecast', '90-Day Forecast', 'Trend']]
        
        for forecast in forecasts:
            metric_name = forecast.get('metric', 'Unknown')
            current = forecast.get('current_value', 0)
            forecast_30 = forecast.get('forecast_30d', current)
            forecast_90 = forecast.get('forecast_90d', current)
            trend = forecast.get('trend', 'stable')
            
            forecast_data.append([
                metric_name,
                f"{current:.2f}",
                f"{forecast_30:.2f}",
                f"{forecast_90:.2f}",
                trend.capitalize()
            ])
        
        forecast_table = Table(forecast_data, colWidths=[2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1*inch])
        forecast_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 1), (3, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ]))
        
        elements.append(forecast_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Placeholder for forecast charts
        if include_charts:
            elements.append(Paragraph("<b>Forecast Trend Charts</b>", self.styles['SubsectionHeader']))
            
            for forecast in forecasts[:3]:  # Show up to 3 forecast charts
                metric_name = forecast.get('metric', 'Unknown')
                elements.append(Paragraph(f"<b>{metric_name} Forecast</b>", self.styles['Normal']))
                elements.append(Paragraph(
                    f"[PLACEHOLDER: Time series forecast chart for {metric_name} would appear here]",
                    self.styles['Normal']
                ))
                placeholder_img = self._create_placeholder_image(
                    f"{metric_name} Forecast Chart", 6*inch, 3*inch
                )
                if placeholder_img:
                    elements.append(placeholder_img)
                elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_recommendations(self, risks: List[Dict[str, Any]]) -> List:
        """Create recommendations section."""
        elements = []
        
        # Collect all recommendations
        all_recommendations = []
        for risk in risks:
            recommendations = self._get_recommendations(risk)
            for rec in recommendations:
                rec['risk_id'] = self._get_risk_id(risk)
                rec['risk_category'] = self._get_category(risk)
                rec['severity'] = self._get_severity_score(risk)
                all_recommendations.append(rec)
        
        # Sort by priority
        priority_order = {'High': 3, 'Medium': 2, 'Low': 1}
        all_recommendations.sort(
            key=lambda r: (priority_order.get(r.get('priority', 'Low'), 1), 
                          -r.get('severity', 0)),
            reverse=True
        )
        
        elements.append(Paragraph(
            f"Total Recommendations: {len(all_recommendations)}",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Group by priority
        high_priority = [r for r in all_recommendations if r.get('priority') == 'High']
        medium_priority = [r for r in all_recommendations if r.get('priority') == 'Medium']
        low_priority = [r for r in all_recommendations if r.get('priority') == 'Low']
        
        # High Priority Recommendations
        if high_priority:
            elements.append(Paragraph("<b>High Priority Recommendations</b>", 
                                    self.styles['SubsectionHeader']))
            for i, rec in enumerate(high_priority[:10], 1):  # Top 10 high priority
                elements.append(Paragraph(
                    f"<b>{i}. {rec.get('title', 'Recommendation')}</b>",
                    self.styles['Normal']
                ))
                elements.append(Paragraph(
                    f"   Risk: {rec.get('risk_category', 'Unknown')} "
                    f"(Severity: {rec.get('severity', 0):.1f})",
                    self.styles['Normal']
                ))
                elements.append(Paragraph(
                    f"   {rec.get('description', 'No description')}",
                    self.styles['Normal']
                ))
                if rec.get('estimated_impact'):
                    elements.append(Paragraph(
                        f"   Estimated Impact: {rec.get('estimated_impact')}",
                        self.styles['Normal']
                    ))
                elements.append(Spacer(1, 0.15*inch))
        
        # Medium Priority
        if medium_priority:
            elements.append(Paragraph("<b>Medium Priority Recommendations</b>", 
                                    self.styles['SubsectionHeader']))
            for i, rec in enumerate(medium_priority[:5], 1):  # Top 5 medium priority
                elements.append(Paragraph(
                    f"<b>{i}. {rec.get('title', 'Recommendation')}</b>",
                    self.styles['Normal']
                ))
                elements.append(Paragraph(
                    f"   {rec.get('description', 'No description')[:150]}...",
                    self.styles['Normal']
                ))
                elements.append(Spacer(1, 0.1*inch))
        
        # Summary table
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph("<b>Recommendations Summary</b>", self.styles['SubsectionHeader']))
        
        summary_data = [
            ['Priority', 'Count', 'Avg Severity'],
            ['High', str(len(high_priority)), 
             f"{sum(r.get('severity', 0) for r in high_priority) / len(high_priority):.1f}" 
             if high_priority else "0.0"],
            ['Medium', str(len(medium_priority)),
             f"{sum(r.get('severity', 0) for r in medium_priority) / len(medium_priority):.1f}" 
             if medium_priority else "0.0"],
            ['Low', str(len(low_priority)),
             f"{sum(r.get('severity', 0) for r in low_priority) / len(low_priority):.1f}" 
             if low_priority else "0.0"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ]))
        
        elements.append(summary_table)
        
        return elements
    
    def _create_graph_snapshot(
        self,
        graph_data: Dict[str, Any],
        include_charts: bool = True
    ) -> List:
        """Create risk graph snapshot section."""
        elements = []
        
        elements.append(Paragraph(
            "The Risk Graph shows relationships between risks, assets, threats, and controls.",
            self.styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Graph statistics
        nodes = graph_data.get('nodes', [])
        edges = graph_data.get('edges', [])
        
        elements.append(Paragraph("<b>Graph Statistics</b>", self.styles['SubsectionHeader']))
        
        stats_data = [
            ['Metric', 'Value'],
            ['Total Nodes', str(len(nodes))],
            ['Total Edges', str(len(edges))],
            ['Node Types', str(len(set(n.get('type') for n in nodes)))],
            ['Relationship Types', str(len(set(e.get('relationship') for e in edges)))],
        ]
        
        if graph_data.get('statistics'):
            stats = graph_data['statistics']
            if 'avg_severity' in stats:
                stats_data.append(['Avg Edge Severity', f"{stats['avg_severity']:.2f}"])
            if 'avg_likelihood' in stats:
                stats_data.append(['Avg Edge Likelihood', f"{stats['avg_likelihood']:.3f}"])
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ]))
        
        elements.append(stats_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Node type breakdown
        if nodes:
            elements.append(Paragraph("<b>Node Type Distribution</b>", self.styles['SubsectionHeader']))
            
            node_types = {}
            for node in nodes:
                node_type = node.get('type', 'Unknown')
                node_types[node_type] = node_types.get(node_type, 0) + 1
            
            node_data = [['Node Type', 'Count']]
            for node_type, count in sorted(node_types.items(), key=lambda x: x[1], reverse=True):
                node_data.append([node_type, str(count)])
            
            node_table = Table(node_data, colWidths=[3*inch, 2*inch])
            node_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))
            
            elements.append(node_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Placeholder for graph visualization
        if include_charts:
            elements.append(Paragraph("<b>Risk Graph Visualization</b>", self.styles['SubsectionHeader']))
            elements.append(Paragraph(
                "[PLACEHOLDER: Interactive or static graph visualization would appear here]",
                self.styles['Normal']
            ))
            elements.append(Paragraph(
                "The graph shows nodes (risks, assets, threats, controls) and edges (relationships) "
                "with severity and likelihood weights.",
                self.styles['Normal']
            ))
            placeholder_img = self._create_placeholder_image(
                "Risk Graph Visualization", 6*inch, 4*inch
            )
            if placeholder_img:
                elements.append(placeholder_img)
        
        # Sample relationships
        if edges:
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph("<b>Key Relationships</b>", self.styles['SubsectionHeader']))
            
            # Show top relationships by severity
            sorted_edges = sorted(
                edges,
                key=lambda e: e.get('severity', 0) * e.get('likelihood', 0),
                reverse=True
            )[:10]
            
            rel_data = [['Source', 'Relationship', 'Target', 'Severity', 'Likelihood']]
            for edge in sorted_edges:
                rel_data.append([
                    edge.get('source', '')[:15],
                    edge.get('relationship', ''),
                    edge.get('target', '')[:15],
                    f"{edge.get('severity', 0):.1f}",
                    f"{edge.get('likelihood', 0):.2f}"
                ])
            
            rel_table = Table(rel_data, colWidths=[1.2*inch, 1.2*inch, 1.2*inch, 1*inch, 1*inch])
            rel_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))
            
            elements.append(rel_table)
        
        return elements
    
    def _add_page_number(self, canvas_obj, doc):
        """Add page number to each page."""
        page_num = canvas_obj.getPageNumber()
        text = f"Page {page_num}"
        canvas_obj.saveState()
        canvas_obj.setFont('Helvetica', 9)
        canvas_obj.drawRightString(
            doc.pagesize[0] - 0.75*inch,
            0.75*inch,
            text
        )
        canvas_obj.restoreState()
    
    def _create_placeholder_image(self, label: str, width: float, height: float) -> Optional[Image]:
        """Create placeholder image for charts."""
        try:
            # Create a simple placeholder image using PIL/Pillow
            from PIL import Image as PILImage, ImageDraw, ImageFont
            
            img = PILImage.new('RGB', (int(width), int(height)), color='white')
            draw = ImageDraw.Draw(img)
            
            # Draw border
            draw.rectangle([(10, 10), (int(width)-10, int(height)-10)], 
                          outline='gray', width=2)
            
            # Draw text
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            text = f"[PLACEHOLDER: {label}]"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            draw.text(
                ((int(width) - text_width) / 2, (int(height) - text_height) / 2),
                text,
                fill='gray',
                font=font
            )
            
            # Save temporary image
            temp_path = self.charts_dir / f"placeholder_{hash(label)}.png"
            img.save(temp_path)
            
            return Image(str(temp_path), width=width, height=height)
        except ImportError:
            # If PIL not available, return None
            return None
        except Exception:
            return None
    
    # Helper methods to extract data from risk dictionaries
    def _get_severity_score(self, risk: Dict[str, Any]) -> float:
        """Extract severity score from risk data."""
        if 'severity_score' in risk:
            return float(risk['severity_score'])
        elif 'severity' in risk and isinstance(risk['severity'], dict):
            return float(risk['severity'].get('overall_score', risk['severity'].get('overall', 0)))
        elif 'risk_score' in risk:
            return float(risk['risk_score'].get('overall', 0)) * 10 if isinstance(risk['risk_score'], dict) else float(risk['risk_score'])
        return 0.0
    
    def _get_impact_score(self, risk: Dict[str, Any]) -> float:
        """Extract impact score from risk data."""
        if 'impact_score' in risk:
            return float(risk['impact_score'])
        elif 'severity' in risk and isinstance(risk['severity'], dict):
            return float(risk['severity'].get('impact_score', risk['severity'].get('impact', 0)))
        elif 'risk_score' in risk and isinstance(risk['risk_score'], dict):
            return float(risk['risk_score'].get('impact', 0)) * 10
        return 0.0
    
    def _get_likelihood_score(self, risk: Dict[str, Any]) -> float:
        """Extract likelihood score from risk data."""
        if 'likelihood_score' in risk:
            return float(risk['likelihood_score'])
        elif 'severity' in risk and isinstance(risk['severity'], dict):
            return float(risk['severity'].get('likelihood_score', risk['severity'].get('likelihood', 0)))
        elif 'risk_score' in risk and isinstance(risk['risk_score'], dict):
            return float(risk['risk_score'].get('likelihood', 0)) * 10
        return 0.0
    
    def _get_category(self, risk: Dict[str, Any]) -> str:
        """Extract category from risk data."""
        if 'category' in risk:
            return str(risk['category'])
        elif 'classification' in risk and isinstance(risk['classification'], dict):
            return str(risk['classification'].get('category', 'Unknown'))
        return 'Unknown'
    
    def _get_risk_id(self, risk: Dict[str, Any]) -> str:
        """Extract risk ID from risk data."""
        return str(risk.get('risk_id', risk.get('id', risk.get('analysis_id', 'Unknown'))))
    
    def _get_risk_name(self, risk: Dict[str, Any]) -> str:
        """Extract risk name from risk data."""
        return str(risk.get('name', risk.get('risk_name', risk.get('title', 'Unnamed Risk'))))
    
    def _get_description(self, risk: Dict[str, Any]) -> str:
        """Extract description from risk data."""
        return str(risk.get('description', risk.get('source_text', risk.get('text', ''))))
    
    def _get_recommendations(self, risk: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract recommendations from risk data."""
        if 'recommendations' in risk:
            recs = risk['recommendations']
            if isinstance(recs, list):
                return [r if isinstance(r, dict) else {'title': str(r)} for r in recs]
        return []
    
    def _get_recommended_action(self, risk: Dict[str, Any]) -> str:
        """Extract recommended action from risk data."""
        if 'recommended_action' in risk:
            return str(risk['recommended_action'])
        elif 'action' in risk:
            return str(risk['action'])
        severity = self._get_severity_score(risk)
        if severity >= 85:
            return "Immediate Action Required"
        elif severity >= 70:
            return "Urgent - Address Within 48 Hours"
        elif severity >= 50:
            return "High Priority - Address Within 1 Week"
        else:
            return "Monitor and Review"
    
    def _get_impact_level(self, risk: Dict[str, Any]) -> int:
        """Get impact level (1-5) for risk matrix."""
        impact = self._get_impact_score(risk)
        if impact >= 80:
            return 5
        elif impact >= 60:
            return 4
        elif impact >= 40:
            return 3
        elif impact >= 20:
            return 2
        else:
            return 1
    
    def _get_likelihood_level(self, risk: Dict[str, Any]) -> int:
        """Get likelihood level (1-5) for risk matrix."""
        likelihood = self._get_likelihood_score(risk)
        if likelihood >= 80:
            return 5
        elif likelihood >= 60:
            return 4
        elif likelihood >= 40:
            return 3
        elif likelihood >= 20:
            return 2
        else:
            return 1
    
    def _get_risk_level_from_matrix(self, impact: int, likelihood: int) -> str:
        """Determine risk level from matrix position."""
        score = impact * likelihood
        if score >= 20:
            return 'critical'
        elif score >= 12:
            return 'high'
        elif score >= 6:
            return 'medium'
        else:
            return 'low'


def generate_pdf_report(
    risk_data: Dict[str, Any],
    output_path: str,
    include_charts: bool = True
) -> str:
    """
    Convenience function to generate comprehensive PDF report.
    
    Args:
        risk_data: Dictionary with risks, forecasts, graph_data, metadata
        output_path: Path to save PDF
        include_charts: Whether to include chart placeholders
        
    Returns:
        Path to generated PDF
    """
    generator = ComprehensivePDFGenerator()
    return generator.generate_comprehensive_report(risk_data, output_path, include_charts)
