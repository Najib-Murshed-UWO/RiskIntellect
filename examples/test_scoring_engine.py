"""Test examples for Risk Scoring Engine."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.analysis.scoring_engine import (
    RiskScoringEngine, RiskSignals, score_risk
)
import json


def example_1_basic_scoring():
    """Example 1: Basic risk scoring."""
    print("=" * 80)
    print("Example 1: Basic Risk Scoring")
    print("=" * 80)
    
    text = """
    Critical security vulnerability detected in production database system. 
    The vulnerability allows unauthorized access to customer financial data. 
    Estimated financial impact: $2.5M. The likelihood of exploitation is 75%. 
    Immediate action required.
    """
    
    result = score_risk(
        text=text,
        classification={'category': 'Cyber', 'subcategory': 'Data Breach'},
        entities=[
            {'type': 'system', 'name': 'database'},
            {'type': 'data', 'name': 'customer data'}
        ]
    )
    
    print("\nInput Text:")
    print(text[:100] + "...")
    
    print("\nRisk Score Results:")
    print(json.dumps(result, indent=2))
    
    print("\nSummary:")
    print(f"  Severity Score: {result['severity_score']}/100")
    print(f"  Likelihood Probability: {result['likelihood_probability']:.1%}")
    print(f"  Impact Rating: {result['impact_rating']}")
    print(f"  Time Horizon: {result['time_horizon']}")
    print(f"  Recommended Action: {result['recommended_action']}")
    print(f"  Confidence: {result['confidence']:.1%}")


def example_2_structured_data():
    """Example 2: Scoring with structured data."""
    print("\n" + "=" * 80)
    print("Example 2: Scoring with Structured Data")
    print("=" * 80)
    
    structured_data = {
        'financial_impact': 500000,  # $500K
        'affected_users': 10000,
        'likelihood': 0.6,  # 60%
        'severity_level': 'high'
    }
    
    result = score_risk(
        text="Data breach affecting customer information.",
        structured_data=structured_data,
        classification={'category': 'Cyber'}
    )
    
    print("\nStructured Data:")
    print(json.dumps(structured_data, indent=2))
    
    print("\nRisk Score Results:")
    print(json.dumps(result, indent=2))


def example_3_financial_risk():
    """Example 3: Financial risk scoring."""
    print("\n" + "=" * 80)
    print("Example 3: Financial Risk Scoring")
    print("=" * 80)
    
    text = """
    Market volatility risk affecting investment portfolio. 
    Currency fluctuations in EUR/USD could result in losses of $500K. 
    The likelihood is possible (40%) over the next quarter.
    """
    
    result = score_risk(
        text=text,
        classification={'category': 'Financial', 'subcategory': 'Market Risk'},
        structured_data={'financial_impact': 500000}
    )
    
    print("\nRisk Score Results:")
    print(json.dumps(result, indent=2))


def example_4_using_engine_directly():
    """Example 4: Using the engine directly with full signals."""
    print("\n" + "=" * 80)
    print("Example 4: Using Engine Directly with Full Signals")
    print("=" * 80)
    
    engine = RiskScoringEngine(use_ml=False, use_scenario=False)
    
    signals = RiskSignals(
        text="Critical system failure affecting production environment. Estimated downtime: 24 hours. Impact: $1M in lost revenue.",
        structured_data={
            'financial_impact': 1000000,
            'downtime_hours': 24
        },
        classification={
            'category': 'Operational',
            'subcategory': 'System Failure'
        },
        entities=[
            {'type': 'system', 'name': 'production environment'}
        ],
        historical_incidents=[
            {'date': '2024-01-01', 'impact': 500000}
        ]
    )
    
    score = engine.score_risk(signals)
    
    print("\nFull Risk Score Object:")
    print(score.to_json())
    
    print("\nKey Metrics:")
    print(f"  Severity: {score.severity_score}/100")
    print(f"  Impact: {score.impact_score}/100 ({score.impact_rating.value})")
    print(f"  Likelihood: {score.likelihood_score}/100 ({score.likelihood_probability:.1%})")
    print(f"  Urgency: {score.urgency_score}/100")
    print(f"  Time Horizon: {score.time_horizon.value}")
    print(f"  Action: {score.recommended_action.value}")
    print(f"  Risk Matrix: {score.risk_matrix_position}")


def example_5_ml_placeholder():
    """Example 5: ML-based scoring (placeholder)."""
    print("\n" + "=" * 80)
    print("Example 5: ML-Based Scoring (Placeholder)")
    print("=" * 80)
    
    engine = RiskScoringEngine(use_ml=True, use_scenario=False)
    
    signals = RiskSignals(
        text="Data breach with high impact and likelihood.",
        classification={'category': 'Cyber'}
    )
    
    score = engine.score_risk(signals)
    
    print("\nML-Based Score (currently falls back to default):")
    print(f"  Severity: {score.severity_score}/100")
    print(f"  Note: ML model not yet implemented, using default scoring")


def example_6_scenario_placeholder():
    """Example 6: Scenario-based scoring (placeholder)."""
    print("\n" + "=" * 80)
    print("Example 6: Scenario-Based Scoring (Placeholder)")
    print("=" * 80)
    
    engine = RiskScoringEngine(use_ml=False, use_scenario=True)
    
    signals = RiskSignals(
        text="Market risk with multiple scenarios.",
        classification={'category': 'Financial'}
    )
    
    score = engine.score_risk(signals)
    
    print("\nScenario-Based Score (currently falls back to default):")
    print(f"  Severity: {score.severity_score}/100")
    print(f"  Note: Scenario reasoning not yet implemented, using default scoring")


def example_7_comparison():
    """Example 7: Compare different risk scenarios."""
    print("\n" + "=" * 80)
    print("Example 7: Risk Score Comparison")
    print("=" * 80)
    
    scenarios = [
        {
            'name': 'High Risk',
            'text': 'Critical data breach. Impact: $5M. Likelihood: 90%. Immediate action required.',
            'category': 'Cyber'
        },
        {
            'name': 'Medium Risk',
            'text': 'System vulnerability detected. Impact: $100K. Likelihood: 40%. Address within month.',
            'category': 'Cyber'
        },
        {
            'name': 'Low Risk',
            'text': 'Minor operational issue. Impact: $10K. Likelihood: 20%. Monitor and review.',
            'category': 'Operational'
        }
    ]
    
    print("\nRisk Score Comparison:")
    print("-" * 80)
    
    for scenario in scenarios:
        result = score_risk(
            text=scenario['text'],
            classification={'category': scenario['category']}
        )
        
        print(f"\n{scenario['name']}:")
        print(f"  Severity: {result['severity_score']}/100")
        print(f"  Impact: {result['impact_rating']} ({result['impact_score']}/100)")
        print(f"  Likelihood: {result['likelihood_probability']:.1%}")
        print(f"  Action: {result['recommended_action']}")


if __name__ == "__main__":
    print("Risk Scoring Engine Examples")
    print("=" * 80)
    
    # Run examples
    example_1_basic_scoring()
    example_2_structured_data()
    example_3_financial_risk()
    example_4_using_engine_directly()
    example_5_ml_placeholder()
    example_6_scenario_placeholder()
    example_7_comparison()
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
