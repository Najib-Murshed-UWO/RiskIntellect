# Risk Knowledge Graph

## Overview

The Risk Knowledge Graph models risk entities and their relationships using NetworkX (in-memory) or Neo4j (persistent storage).

## Features

- **Node Types**: Assets, Threats, Controls, Risks, Vulnerabilities
- **Relationship Types**: Causal, Dependency, Mitigation, and more
- **Edge Enrichment**: Severity (0-100) and Likelihood (0.0-1.0) on edges
- **Dual Backend**: NetworkX for in-memory, Neo4j for persistent storage
- **API Export**: Multiple export formats (standard, Cytoscape, D3.js)

## Quick Start

```python
from app.core.graph.knowledge_graph import (
    RiskKnowledgeGraph, NodeType, RelationshipType
)

# Create graph
graph = RiskKnowledgeGraph(use_neo4j=False)

# Add nodes
asset = graph.add_node("asset_001", NodeType.ASSET, "Database")
threat = graph.add_node("threat_001", NodeType.THREAT, "Data Breach")

# Add edge with severity and likelihood
graph.add_edge(
    "threat_001", "asset_001",
    RelationshipType.AFFECTS,
    severity=85.0,
    likelihood=0.75
)

# Export to API format
api_data = graph.export_to_api_format()
```

## Node Types

- **Asset**: Systems, data, infrastructure at risk
- **Threat**: Potential harm or danger
- **Control**: Mitigation measures
- **Risk**: Risk events or scenarios
- **Vulnerability**: Weaknesses that can be exploited

## Relationship Types

- **CAUSES**: Source causes target
- **AFFECTS**: Source affects target
- **MITIGATES**: Source mitigates target
- **DEPENDS_ON**: Source depends on target
- **TRIGGERS**: Source triggers target
- **EXPLOITS**: Source exploits target
- **PROTECTS**: Source protects target
- **CORRELATES_WITH**: Source correlates with target
- **CONTAINS**: Source contains target

## Edge Enrichment

Edges can be enriched with:
- **Severity** (0-100): Impact severity of the relationship
- **Likelihood** (0.0-1.0): Probability of the relationship
- **Weight**: Automatically calculated as (severity/100) × likelihood

## API Export Format

```json
{
  "graph_id": "uuid",
  "metadata": {
    "created_at": "2024-01-15T10:30:00",
    "backend": "networkx",
    "directed": true,
    "multigraph": true
  },
  "statistics": {
    "total_nodes": 10,
    "total_edges": 15,
    "node_types": {"Asset": 5, "Threat": 3, "Control": 2},
    "relationship_types": {"AFFECTS": 8, "MITIGATES": 7},
    "avg_severity": 75.5,
    "avg_likelihood": 0.65
  },
  "nodes": [
    {
      "id": "asset_001",
      "type": "Asset",
      "label": "Database",
      "properties": {...}
    }
  ],
  "edges": [
    {
      "source": "threat_001",
      "target": "asset_001",
      "relationship": "AFFECTS",
      "severity": 85.0,
      "likelihood": 0.75,
      "weight": 0.6375,
      "properties": {...}
    }
  ]
}
```

## Examples

See `examples/test_knowledge_graph.py` for comprehensive examples.

## Neo4j Integration

To use Neo4j (placeholder for future implementation):

```python
graph = RiskKnowledgeGraph(
    use_neo4j=True,
    neo4j_uri="bolt://localhost:7687"
)
```

## Graph Analysis

- **Centrality**: Degree, betweenness, PageRank
- **Path Finding**: Find paths between nodes
- **Neighbor Queries**: Get connected nodes
- **Relationship Filtering**: Filter by relationship type
