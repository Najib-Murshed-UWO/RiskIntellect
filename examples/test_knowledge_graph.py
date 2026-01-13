"""Test examples for Risk Knowledge Graph."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.graph.knowledge_graph import (
    RiskKnowledgeGraph, NodeType, RelationshipType, GraphExporter
)
import json


def example_1_basic_graph():
    """Example 1: Create basic knowledge graph."""
    print("=" * 80)
    print("Example 1: Basic Knowledge Graph")
    print("=" * 80)
    
    # Create graph
    graph = RiskKnowledgeGraph(use_neo4j=False)
    
    # Add nodes
    db_node = graph.add_node(
        node_id="asset_db_001",
        node_type=NodeType.ASSET,
        label="Customer Database",
        properties={"criticality": "high", "location": "production"}
    )
    
    threat_node = graph.add_node(
        node_id="threat_breach_001",
        node_type=NodeType.THREAT,
        label="Data Breach",
        properties={"category": "cyber", "severity": "critical"}
    )
    
    control_node = graph.add_node(
        node_id="control_encryption_001",
        node_type=NodeType.CONTROL,
        label="Data Encryption",
        properties={"type": "preventive", "status": "active"}
    )
    
    # Add edges with severity and likelihood
    graph.add_edge(
        source_id="threat_breach_001",
        target_id="asset_db_001",
        relationship=RelationshipType.AFFECTS,
        severity=85.0,
        likelihood=0.75
    )
    
    graph.add_edge(
        source_id="control_encryption_001",
        target_id="threat_breach_001",
        relationship=RelationshipType.MITIGATES,
        severity=60.0,  # Mitigation reduces severity
        likelihood=0.3  # Reduces likelihood
    )
    
    # Export to API format
    api_data = graph.export_to_api_format()
    
    print("\nGraph Structure:")
    print(json.dumps(api_data, indent=2))
    
    print("\nSummary:")
    print(f"  Nodes: {api_data['statistics']['total_nodes']}")
    print(f"  Edges: {api_data['statistics']['total_edges']}")
    print(f"  Average Severity: {api_data['statistics']['avg_severity']:.2f}")
    print(f"  Average Likelihood: {api_data['statistics']['avg_likelihood']:.3f}")


def example_2_enrich_edges():
    """Example 2: Enrich edges with severity and likelihood."""
    print("\n" + "=" * 80)
    print("Example 2: Enrich Edges with Severity and Likelihood")
    print("=" * 80)
    
    graph = RiskKnowledgeGraph()
    
    # Add nodes
    graph.add_node("asset_server_001", NodeType.ASSET, "Production Server")
    graph.add_node("threat_ddos_001", NodeType.THREAT, "DDoS Attack")
    graph.add_node("control_firewall_001", NodeType.CONTROL, "Firewall")
    
    # Add edge without severity/likelihood initially
    graph.add_edge(
        "threat_ddos_001",
        "asset_server_001",
        RelationshipType.AFFECTS,
        severity=0.0,
        likelihood=0.0
    )
    
    # Enrich the edge
    enriched_edge = graph.enrich_edge(
        "threat_ddos_001",
        "asset_server_001",
        RelationshipType.AFFECTS,
        severity=90.0,
        likelihood=0.65
    )
    
    print("\nOriginal Edge (before enrichment):")
    edges = graph.get_edges("threat_ddos_001")
    if edges:
        print(f"  Severity: {edges[0].severity}")
        print(f"  Likelihood: {edges[0].likelihood}")
        print(f"  Weight: {edges[0].weight}")
    
    print("\nEnriched Edge:")
    if enriched_edge:
        print(f"  Severity: {enriched_edge.severity}")
        print(f"  Likelihood: {enriched_edge.likelihood}")
        print(f"  Weight: {enriched_edge.weight}")


def example_3_complex_scenario():
    """Example 3: Complex risk scenario with multiple relationships."""
    print("\n" + "=" * 80)
    print("Example 3: Complex Risk Scenario")
    print("=" * 80)
    
    graph = RiskKnowledgeGraph()
    
    # Assets
    graph.add_node("asset_payment_system", NodeType.ASSET, "Payment Processing System",
                  properties={"criticality": "critical", "value": 5000000})
    graph.add_node("asset_customer_data", NodeType.ASSET, "Customer PII Database",
                  properties={"criticality": "high", "records": 100000})
    
    # Threats
    graph.add_node("threat_ransomware", NodeType.THREAT, "Ransomware Attack",
                  properties={"category": "cyber", "sophistication": "high"})
    graph.add_node("threat_insider", NodeType.THREAT, "Insider Threat",
                  properties={"category": "human", "probability": "medium"})
    
    # Vulnerabilities
    graph.add_node("vuln_unpatched", NodeType.VULNERABILITY, "Unpatched Software",
                  properties={"cve": "CVE-2024-XXXX", "severity": "high"})
    
    # Controls
    graph.add_node("control_backup", NodeType.CONTROL, "Automated Backups",
                  properties={"frequency": "daily", "status": "active"})
    graph.add_node("control_monitoring", NodeType.CONTROL, "Security Monitoring",
                  properties={"type": "detective", "coverage": "80%"})
    graph.add_node("control_access_control", NodeType.CONTROL, "Access Control",
                  properties={"type": "preventive", "mfa": True})
    
    # Relationships with severity and likelihood
    # Threat affects assets
    graph.add_edge("threat_ransomware", "asset_payment_system",
                  RelationshipType.AFFECTS, severity=95.0, likelihood=0.7)
    graph.add_edge("threat_ransomware", "asset_customer_data",
                  RelationshipType.AFFECTS, severity=90.0, likelihood=0.7)
    
    # Vulnerability enables threat
    graph.add_edge("vuln_unpatched", "threat_ransomware",
                  RelationshipType.ENABLES, severity=85.0, likelihood=0.8)
    
    # Threat causes other threats
    graph.add_edge("threat_ransomware", "threat_insider",
                  RelationshipType.TRIGGERS, severity=60.0, likelihood=0.4)
    
    # Controls mitigate threats
    graph.add_edge("control_backup", "threat_ransomware",
                  RelationshipType.MITIGATES, severity=50.0, likelihood=0.3)
    graph.add_edge("control_monitoring", "threat_ransomware",
                  RelationshipType.MITIGATES, severity=40.0, likelihood=0.2)
    graph.add_edge("control_access_control", "threat_insider",
                  RelationshipType.MITIGATES, severity=70.0, likelihood=0.25)
    
    # Assets depend on each other
    graph.add_edge("asset_payment_system", "asset_customer_data",
                  RelationshipType.DEPENDS_ON, severity=80.0, likelihood=1.0)
    
    # Export
    api_data = graph.export_to_api_format()
    
    print("\nGraph Statistics:")
    print(f"  Total Nodes: {api_data['statistics']['total_nodes']}")
    print(f"  Total Edges: {api_data['statistics']['total_edges']}")
    print(f"\n  Node Types:")
    for node_type, count in api_data['statistics']['node_types'].items():
        print(f"    {node_type}: {count}")
    print(f"\n  Relationship Types:")
    for rel_type, count in api_data['statistics']['relationship_types'].items():
        print(f"    {rel_type}: {count}")
    
    print(f"\n  Average Severity: {api_data['statistics']['avg_severity']:.2f}")
    print(f"  Average Likelihood: {api_data['statistics']['avg_likelihood']:.3f}")
    
    # Find paths
    paths = graph.find_paths("vuln_unpatched", "asset_payment_system", max_length=3)
    print(f"\n  Paths from vulnerability to payment system: {len(paths)}")
    for i, path in enumerate(paths[:3], 1):
        print(f"    Path {i}: {' -> '.join(path)}")


def example_4_api_export_formats():
    """Example 4: Export to different API formats."""
    print("\n" + "=" * 80)
    print("Example 4: API Export Formats")
    print("=" * 80)
    
    graph = RiskKnowledgeGraph()
    
    # Create simple graph
    graph.add_node("asset_001", NodeType.ASSET, "Database")
    graph.add_node("threat_001", NodeType.THREAT, "Data Breach")
    graph.add_edge("threat_001", "asset_001", RelationshipType.AFFECTS,
                  severity=85.0, likelihood=0.75)
    
    # Standard API format
    print("\n1. Standard API Format:")
    api_data = graph.export_to_api_format()
    print(json.dumps(api_data, indent=2))
    
    # Cytoscape format
    print("\n2. Cytoscape.js Format:")
    cytoscape_data = GraphExporter.to_cytoscape(graph)
    print(json.dumps(cytoscape_data, indent=2))
    
    # D3.js format
    print("\n3. D3.js Force-Directed Format:")
    d3_data = GraphExporter.to_d3_force(graph)
    print(json.dumps(d3_data, indent=2))
    
    # JSON string
    print("\n4. JSON String Export:")
    json_str = graph.export_to_json()
    print(json_str[:500] + "...")


def example_5_centrality_analysis():
    """Example 5: Centrality analysis."""
    print("\n" + "=" * 80)
    print("Example 5: Centrality Analysis")
    print("=" * 80)
    
    graph = RiskKnowledgeGraph()
    
    # Create hub node (highly connected)
    graph.add_node("hub_asset", NodeType.ASSET, "Central Database")
    
    # Create multiple threats
    for i in range(5):
        threat_id = f"threat_{i}"
        graph.add_node(threat_id, NodeType.THREAT, f"Threat {i}")
        graph.add_edge(threat_id, "hub_asset", RelationshipType.AFFECTS,
                      severity=70.0 + i*5, likelihood=0.5 + i*0.1)
    
    # Calculate centrality
    centrality = graph.calculate_centrality()
    
    print("\nCentrality Metrics:")
    for node_id, metrics in centrality.items():
        node = graph.get_node(node_id)
        print(f"\n  {node.label if node else node_id}:")
        print(f"    Degree: {metrics['degree']:.3f}")
        print(f"    Betweenness: {metrics['betweenness']:.3f}")
        print(f"    PageRank: {metrics['pagerank']:.3f}")


def example_6_neighbors_and_paths():
    """Example 6: Query neighbors and find paths."""
    print("\n" + "=" * 80)
    print("Example 6: Neighbors and Paths")
    print("=" * 80)
    
    graph = RiskKnowledgeGraph()
    
    # Create graph
    graph.add_node("asset_001", NodeType.ASSET, "Server")
    graph.add_node("threat_001", NodeType.THREAT, "Malware")
    graph.add_node("threat_002", NodeType.THREAT, "DDoS")
    graph.add_node("control_001", NodeType.CONTROL, "Firewall")
    
    graph.add_edge("threat_001", "asset_001", RelationshipType.AFFECTS,
                  severity=80.0, likelihood=0.7)
    graph.add_edge("threat_002", "asset_001", RelationshipType.AFFECTS,
                  severity=75.0, likelihood=0.6)
    graph.add_edge("control_001", "threat_001", RelationshipType.MITIGATES,
                  severity=50.0, likelihood=0.3)
    
    # Get neighbors
    neighbors = graph.get_neighbors("asset_001")
    print("\nNeighbors of 'Server' asset:")
    for neighbor in neighbors:
        print(f"  - {neighbor.label} ({neighbor.type.value})")
    
    # Get edges
    edges = graph.get_edges("asset_001")
    print("\nEdges connected to 'Server' asset:")
    for edge in edges:
        source_node = graph.get_node(edge.source)
        target_node = graph.get_node(edge.target)
        print(f"  {source_node.label if source_node else edge.source} "
              f"--[{edge.relationship.value}]--> "
              f"{target_node.label if target_node else edge.target}")
        print(f"    Severity: {edge.severity}, Likelihood: {edge.likelihood:.2f}")
    
    # Find paths
    paths = graph.find_paths("control_001", "asset_001")
    print(f"\nPaths from Firewall to Server: {len(paths)}")
    for path in paths:
        path_labels = [graph.get_node(nid).label if graph.get_node(nid) else nid 
                      for nid in path]
        print(f"  {' -> '.join(path_labels)}")


if __name__ == "__main__":
    print("Risk Knowledge Graph Examples")
    print("=" * 80)
    
    # Run examples
    example_1_basic_graph()
    example_2_enrich_edges()
    example_3_complex_scenario()
    example_4_api_export_formats()
    example_5_centrality_analysis()
    example_6_neighbors_and_paths()
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
