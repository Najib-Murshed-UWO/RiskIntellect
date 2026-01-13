"""Test examples for risk entity extraction."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.analysis.risk_entity_extractor import extract_risk_entities, RiskEntityExtractor
import json


def example_1_cyber_risk():
    """Example 1: Cyber risk extraction."""
    text = """
    Critical security vulnerability detected in our production database system. 
    The vulnerability allows unauthorized access to customer financial data including 
    credit card numbers and personal information. Immediate action required. 
    Estimated financial impact: $2.5M in potential fines and customer compensation. 
    The likelihood of exploitation is high (75%) given the public disclosure of 
    the vulnerability. We should implement immediate patching, enhance monitoring, 
    and conduct a security audit. Additionally, we need to notify affected customers 
    and regulatory authorities within 72 hours as per GDPR requirements.
    """
    
    print("=" * 80)
    print("Example 1: Cyber Risk Extraction")
    print("=" * 80)
    print("\nInput Text:")
    print(text[:200] + "...")
    
    result = extract_risk_entities(text)
    parsed = json.loads(result)
    
    print("\nExtracted Entities:")
    print(json.dumps(parsed, indent=2))
    
    print("\nSummary:")
    print(f"  Risk Category: {parsed.get('risk_category')}")
    print(f"  Subcategory: {parsed.get('risk_subcategory')}")
    print(f"  Impact Level: {parsed.get('impact', {}).get('level')}")
    print(f"  Financial Impact: {parsed.get('impact', {}).get('financial_impact')}")
    print(f"  Likelihood: {parsed.get('likelihood', {}).get('level')}")
    print(f"  Probability: {parsed.get('likelihood', {}).get('probability')}%")
    print(f"  Assets Found: {len(parsed.get('assets', []))}")
    print(f"  Mitigations Found: {len(parsed.get('mitigation', []))}")


def example_2_financial_risk():
    """Example 2: Financial risk extraction."""
    text = """
    Market volatility risk affecting our investment portfolio. Currency fluctuations 
    in EUR/USD exchange rates could result in significant losses of approximately 
    $500K. The likelihood of this occurring is possible (40%) over the next quarter. 
    We should consider hedging strategies, diversify investments, and establish 
    risk limits. The trading platform and financial systems are at risk.
    """
    
    print("\n" + "=" * 80)
    print("Example 2: Financial Risk Extraction")
    print("=" * 80)
    print("\nInput Text:")
    print(text[:200] + "...")
    
    result = extract_risk_entities(text)
    parsed = json.loads(result)
    
    print("\nExtracted Entities:")
    print(json.dumps(parsed, indent=2))


def example_3_operational_risk():
    """Example 3: Operational risk extraction."""
    text = """
    Supply chain disruption risk due to vendor dependency. Our primary supplier 
    is experiencing operational issues that could lead to production delays. 
    The impact would be high, affecting our manufacturing process and potentially 
    causing $1M in lost revenue. The likelihood is likely (60%) given current 
    supplier status. Mitigation includes identifying alternative suppliers, 
    establishing backup inventory, and improving vendor risk monitoring.
    """
    
    print("\n" + "=" * 80)
    print("Example 3: Operational Risk Extraction")
    print("=" * 80)
    print("\nInput Text:")
    print(text[:200] + "...")
    
    result = extract_risk_entities(text)
    parsed = json.loads(result)
    
    print("\nExtracted Entities:")
    print(json.dumps(parsed, indent=2))


def example_4_compliance_risk():
    """Example 4: Compliance risk extraction."""
    text = """
    GDPR compliance violation risk identified during audit. Our data processing 
    procedures may not fully comply with GDPR requirements, potentially resulting 
    in regulatory fines up to 4% of annual revenue (approximately $2M). The 
    likelihood of regulatory action is possible (30%) if not addressed. We need 
    to update data protection policies, implement privacy controls, conduct 
    employee training, and establish data processing agreements.
    """
    
    print("\n" + "=" * 80)
    print("Example 4: Compliance Risk Extraction")
    print("=" * 80)
    print("\nInput Text:")
    print(text[:200] + "...")
    
    result = extract_risk_entities(text)
    parsed = json.loads(result)
    
    print("\nExtracted Entities:")
    print(json.dumps(parsed, indent=2))


def example_5_comprehensive():
    """Example 5: Comprehensive risk with all elements."""
    text = """
    Critical cyber security incident affecting our customer database. A data breach 
    has exposed sensitive customer information including names, email addresses, 
    and payment card data. The financial impact is estimated at $3.5M including 
    regulatory fines, customer compensation, and remediation costs. The likelihood 
    of further exploitation is almost certain (90%) given the exposed data. 
    Immediate actions required: contain the breach, notify affected customers, 
    enhance security monitoring, implement multi-factor authentication, conduct 
    forensic investigation, and update incident response procedures. The database 
    server and customer data are the primary assets at risk.
    """
    
    print("\n" + "=" * 80)
    print("Example 5: Comprehensive Risk Extraction")
    print("=" * 80)
    print("\nInput Text:")
    print(text)
    
    extractor = RiskEntityExtractor()
    result = extractor.extract_risk_entities(text)
    
    print("\nExtracted Entities (Structured):")
    print(json.dumps(result, indent=2))
    
    print("\nDetailed Breakdown:")
    print(f"\n1. Risk Category:")
    print(f"   Category: {result.get('risk_category')}")
    print(f"   Subcategory: {result.get('risk_subcategory')}")
    print(f"   Confidence: {result.get('confidence_scores', {}).get('risk_category', 0):.2f}")
    
    print(f"\n2. Assets ({len(result.get('assets', []))} found):")
    for asset in result.get('assets', [])[:5]:
        print(f"   - {asset.get('name', 'N/A')} ({asset.get('type')})")
    
    print(f"\n3. Impact:")
    impact = result.get('impact', {})
    print(f"   Level: {impact.get('level')}")
    print(f"   Score: {impact.get('score')}")
    print(f"   Financial: {impact.get('financial_impact')}")
    print(f"   Description: {impact.get('description', 'N/A')[:100]}...")
    
    print(f"\n4. Likelihood:")
    likelihood = result.get('likelihood', {})
    print(f"   Level: {likelihood.get('level')}")
    print(f"   Probability: {likelihood.get('probability')}%")
    print(f"   Description: {likelihood.get('description', 'N/A')[:100]}...")
    
    print(f"\n5. Mitigation Strategies ({len(result.get('mitigation', []))} found):")
    for i, mitigation in enumerate(result.get('mitigation', [])[:5], 1):
        print(f"   {i}. [{mitigation.get('type')}] {mitigation.get('text', '')[:80]}...")


if __name__ == "__main__":
    print("Risk Entity Extraction Examples")
    print("=" * 80)
    
    # Run examples
    example_1_cyber_risk()
    example_2_financial_risk()
    example_3_operational_risk()
    example_4_compliance_risk()
    example_5_comprehensive()
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
