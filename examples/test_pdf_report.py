"""Test examples for comprehensive PDF report generation."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.reports.comprehensive_pdf_generator import ComprehensivePDFGenerator, generate_pdf_report
from datetime import datetime


def example_1_basic_report():
    """Example 1: Generate basic PDF report."""
    print("=" * 80)
    print("Example 1: Basic PDF Report Generation")
    print("=" * 80)
    
    # Sample risk data
    risk_data = {
        'metadata': {
            'organization': 'Example Corp',
            'report_period': 'Q1 2024',
            'generated_by': 'RiskIntellect System'
        },
        'risks': [
            {
                'risk_id': 'risk_001',
                'name': 'Data Breach Risk',
                'category': 'Cyber',
                'severity_score': 85.5,
                'impact_score': 90.0,
                'likelihood_score': 80.0,
                'description': 'Critical security vulnerability in customer database',
                'recommendations': [
                    {
                        'title': 'Implement Enhanced Security Monitoring',
                        'description': 'Deploy advanced threat detection systems',
                        'priority': 'High',
                        'estimated_impact': 'High - Can reduce risk by 30%'
                    }
                ]
            },
            {
                'risk_id': 'risk_002',
                'name': 'Market Volatility Risk',
                'category': 'Financial',
                'severity_score': 72.0,
                'impact_score': 75.0,
                'likelihood_score': 70.0,
                'description': 'Market volatility affecting investment portfolio',
                'recommendations': [
                    {
                        'title': 'Diversify Investment Portfolio',
                        'description': 'Reduce concentration risk',
                        'priority': 'Medium',
                        'estimated_impact': 'Medium - Can reduce risk by 20%'
                    }
                ]
            },
            {
                'risk_id': 'risk_003',
                'name': 'Supply Chain Disruption',
                'category': 'Operational',
                'severity_score': 68.5,
                'impact_score': 70.0,
                'likelihood_score': 65.0,
                'description': 'Vendor dependency creating operational risk',
                'recommendations': [
                    {
                        'title': 'Identify Alternative Suppliers',
                        'description': 'Establish backup vendor relationships',
                        'priority': 'Medium',
                        'estimated_impact': 'Medium - Can reduce risk by 25%'
                    }
                ]
            }
        ]
    }
    
    # Generate report
    output_path = "reports/comprehensive_risk_report.pdf"
    generator = ComprehensivePDFGenerator()
    
    result = generator.generate_comprehensive_report(
        risk_data,
        output_path,
        include_charts=True
    )
    
    print(f"\nPDF Report Generated: {result}")
    print(f"File size: {Path(result).stat().st_size / 1024:.2f} KB")
    print("\nReport includes:")
    print("  ✓ Executive Summary")
    print("  ✓ Risk Matrix")
    print("  ✓ Top 10 Risks")
    print("  ✓ Recommendations")
    print("  ✓ Chart placeholders")


def example_2_with_forecasts():
    """Example 2: Report with forecast data."""
    print("\n" + "=" * 80)
    print("Example 2: PDF Report with Forecasts")
    print("=" * 80)
    
    risk_data = {
        'metadata': {
            'organization': 'TechCorp Inc',
            'report_period': 'January 2024'
        },
        'risks': [
            {
                'risk_id': 'risk_001',
                'name': 'Cyber Security Risk',
                'category': 'Cyber',
                'severity_score': 88.0,
                'impact_score': 92.0,
                'likelihood_score': 85.0,
                'recommendations': [
                    {
                        'title': 'Immediate Security Patch',
                        'priority': 'High',
                        'description': 'Apply critical security patches',
                        'estimated_impact': 'High'
                    }
                ]
            }
        ],
        'forecasts': [
            {
                'metric': 'Risk Severity Score',
                'current_value': 75.5,
                'forecast_30d': 78.2,
                'forecast_90d': 82.0,
                'trend': 'increasing'
            },
            {
                'metric': 'Risk Frequency',
                'current_value': 5.2,
                'forecast_30d': 6.1,
                'forecast_90d': 7.0,
                'trend': 'increasing'
            },
            {
                'metric': 'Average Impact',
                'current_value': 70.0,
                'forecast_30d': 72.5,
                'forecast_90d': 75.0,
                'trend': 'increasing'
            }
        ]
    }
    
    output_path = "reports/report_with_forecasts.pdf"
    result = generate_pdf_report(risk_data, output_path, include_charts=True)
    
    print(f"\nPDF Report Generated: {result}")
    print("Report includes forecast trends section")


def example_3_with_graph():
    """Example 3: Report with graph snapshot."""
    print("\n" + "=" * 80)
    print("Example 3: PDF Report with Graph Snapshot")
    print("=" * 80)
    
    risk_data = {
        'metadata': {
            'organization': 'FinanceCorp',
            'report_period': 'Q1 2024'
        },
        'risks': [
            {
                'risk_id': 'risk_001',
                'name': 'Financial Risk',
                'category': 'Financial',
                'severity_score': 80.0,
                'impact_score': 85.0,
                'likelihood_score': 75.0,
                'recommendations': []
            }
        ],
        'graph_data': {
            'nodes': [
                {'id': 'asset_001', 'type': 'Asset', 'label': 'Payment System'},
                {'id': 'threat_001', 'type': 'Threat', 'label': 'Fraud'},
                {'id': 'control_001', 'type': 'Control', 'label': 'Fraud Detection'}
            ],
            'edges': [
                {
                    'source': 'threat_001',
                    'target': 'asset_001',
                    'relationship': 'AFFECTS',
                    'severity': 85.0,
                    'likelihood': 0.75
                },
                {
                    'source': 'control_001',
                    'target': 'threat_001',
                    'relationship': 'MITIGATES',
                    'severity': 60.0,
                    'likelihood': 0.3
                }
            ],
            'statistics': {
                'total_nodes': 3,
                'total_edges': 2,
                'avg_severity': 72.5,
                'avg_likelihood': 0.525
            }
        }
    }
    
    output_path = "reports/report_with_graph.pdf"
    result = generate_pdf_report(risk_data, output_path, include_charts=True)
    
    print(f"\nPDF Report Generated: {result}")
    print("Report includes risk graph snapshot section")


def example_4_complete_report():
    """Example 4: Complete report with all sections."""
    print("\n" + "=" * 80)
    print("Example 4: Complete Comprehensive Report")
    print("=" * 80)
    
    # Generate sample risks
    risks = []
    for i in range(15):
        risks.append({
            'risk_id': f'risk_{i+1:03d}',
            'name': f'Risk {i+1}',
            'category': ['Cyber', 'Financial', 'Operational', 'Compliance'][i % 4],
            'severity_score': 50.0 + (i * 3),
            'impact_score': 55.0 + (i * 2.5),
            'likelihood_score': 45.0 + (i * 2.5),
            'description': f'Description for risk {i+1}',
            'recommendations': [
                {
                    'title': f'Recommendation {i+1}',
                    'description': f'Action item for risk {i+1}',
                    'priority': ['High', 'Medium', 'Low'][i % 3],
                    'estimated_impact': 'Medium'
                }
            ]
        })
    
    risk_data = {
        'metadata': {
            'organization': 'Enterprise Corp',
            'report_period': 'Q1 2024',
            'generated_by': 'RiskIntellect v1.0'
        },
        'risks': risks,
        'forecasts': [
            {
                'metric': 'Overall Risk Severity',
                'current_value': 72.5,
                'forecast_30d': 75.0,
                'forecast_90d': 78.5,
                'trend': 'increasing'
            },
            {
                'metric': 'Risk Frequency',
                'current_value': 8.5,
                'forecast_30d': 9.2,
                'forecast_90d': 10.0,
                'trend': 'increasing'
            }
        ],
        'graph_data': {
            'nodes': [
                {'id': f'node_{i}', 'type': ['Asset', 'Threat', 'Control'][i % 3], 
                 'label': f'Node {i}'}
                for i in range(10)
            ],
            'edges': [
                {
                    'source': f'node_{i}',
                    'target': f'node_{i+1}',
                    'relationship': 'AFFECTS',
                    'severity': 70.0 + i * 2,
                    'likelihood': 0.5 + i * 0.05
                }
                for i in range(8)
            ],
            'statistics': {
                'total_nodes': 10,
                'total_edges': 8,
                'avg_severity': 75.0,
                'avg_likelihood': 0.65
            }
        }
    }
    
    output_path = "reports/complete_comprehensive_report.pdf"
    result = generate_pdf_report(risk_data, output_path, include_charts=True)
    
    print(f"\nComplete PDF Report Generated: {result}")
    print(f"File size: {Path(result).stat().st_size / 1024:.2f} KB")
    print("\nReport Sections:")
    print("  ✓ Title Page")
    print("  ✓ Executive Summary")
    print("  ✓ Risk Matrix (5x5)")
    print("  ✓ Top 10 Risks")
    print("  ✓ Forecast Trends")
    print("  ✓ Recommendations")
    print("  ✓ Risk Graph Snapshot")
    print("  ✓ Chart placeholders")


if __name__ == "__main__":
    print("Comprehensive PDF Report Generation Examples")
    print("=" * 80)
    
    # Create reports directory
    Path("reports").mkdir(exist_ok=True)
    
    try:
        example_1_basic_report()
        example_2_with_forecasts()
        example_3_with_graph()
        example_4_complete_report()
        
        print("\n" + "=" * 80)
        print("All examples completed successfully!")
        print("=" * 80)
        print("\nGenerated PDF files are in the 'reports/' directory")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
