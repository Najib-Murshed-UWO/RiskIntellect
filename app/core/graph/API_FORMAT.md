# Knowledge Graph API Export Format

## Standard API Format

The knowledge graph exports data in a standardized JSON format suitable for API responses.

### Complete Structure

```json
{
  "graph_id": "550e8400-e29b-41d4-a716-446655440000",
  "metadata": {
    "created_at": "2024-01-15T10:30:00Z",
    "backend": "networkx",
    "directed": true,
    "multigraph": true
  },
  "statistics": {
    "total_nodes": 10,
    "total_edges": 15,
    "node_types": {
      "Asset": 5,
      "Threat": 3,
      "Control": 2
    },
    "relationship_types": {
      "AFFECTS": 8,
      "MITIGATES": 5,
      "DEPENDS_ON": 2
    },
    "avg_severity": 75.5,
    "avg_likelihood": 0.65
  },
  "nodes": [
    {
      "id": "asset_db_001",
      "type": "Asset",
      "label": "Customer Database",
      "properties": {
        "criticality": "high",
        "location": "production",
        "value": 5000000
      }
    },
    {
      "id": "threat_breach_001",
      "type": "Threat",
      "label": "Data Breach",
      "properties": {
        "category": "cyber",
        "severity": "critical"
      }
    },
    {
      "id": "control_encryption_001",
      "type": "Control",
      "label": "Data Encryption",
      "properties": {
        "type": "preventive",
        "status": "active"
      }
    }
  ],
  "edges": [
    {
      "source": "threat_breach_001",
      "target": "asset_db_001",
      "relationship": "AFFECTS",
      "severity": 85.0,
      "likelihood": 0.75,
      "weight": 0.6375,
      "properties": {
        "detected_at": "2024-01-15",
        "confidence": 0.9
      }
    },
    {
      "source": "control_encryption_001",
      "target": "threat_breach_001",
      "relationship": "MITIGATES",
      "severity": 60.0,
      "likelihood": 0.3,
      "weight": 0.18,
      "properties": {
        "effectiveness": 0.7
      }
    }
  ]
}
```

## Field Descriptions

### Top-Level Fields

- **graph_id**: Unique identifier for the graph
- **metadata**: Graph metadata
- **statistics**: Aggregated statistics
- **nodes**: Array of graph nodes
- **edges**: Array of graph edges

### Metadata

- **created_at**: ISO 8601 timestamp
- **backend**: "networkx" or "neo4j"
- **directed**: Boolean indicating directed graph
- **multigraph**: Boolean indicating multiple edges allowed

### Statistics

- **total_nodes**: Total number of nodes
- **total_edges**: Total number of edges
- **node_types**: Count of each node type
- **relationship_types**: Count of each relationship type
- **avg_severity**: Average edge severity (0-100)
- **avg_likelihood**: Average edge likelihood (0.0-1.0)

### Node Structure

```json
{
  "id": "unique_node_id",
  "type": "Asset|Threat|Control|Risk|Vulnerability",
  "label": "Human-readable label",
  "properties": {
    "key": "value"
  }
}
```

### Edge Structure

```json
{
  "source": "source_node_id",
  "target": "target_node_id",
  "relationship": "AFFECTS|MITIGATES|CAUSES|...",
  "severity": 85.0,
  "likelihood": 0.75,
  "weight": 0.6375,
  "properties": {
    "key": "value"
  }
}
```

**Edge Calculations:**
- `weight = (severity / 100.0) × likelihood`
- `severity`: 0-100 (impact severity)
- `likelihood`: 0.0-1.0 (probability)

## Alternative Export Formats

### Cytoscape.js Format

```json
{
  "elements": {
    "nodes": [
      {
        "data": {
          "id": "asset_001",
          "label": "Database",
          "type": "Asset",
          "criticality": "high"
        }
      }
    ],
    "edges": [
      {
        "data": {
          "id": "edge_001",
          "source": "threat_001",
          "target": "asset_001",
          "relationship": "AFFECTS",
          "severity": 85.0,
          "likelihood": 0.75,
          "weight": 0.6375
        }
      }
    ]
  },
  "metadata": {...},
  "statistics": {...}
}
```

### D3.js Force-Directed Format

```json
{
  "nodes": [
    {
      "id": "asset_001",
      "type": "Asset",
      "label": "Database",
      "properties": {...}
    }
  ],
  "links": [
    {
      "source": "threat_001",
      "target": "asset_001",
      "relationship": "AFFECTS",
      "severity": 85.0,
      "likelihood": 0.75,
      "weight": 0.6375
    }
  ],
  "metadata": {...},
  "statistics": {...}
}
```

## Usage in FastAPI

```python
from fastapi import APIRouter
from app.core.graph.knowledge_graph import RiskKnowledgeGraph

router = APIRouter()

@router.get("/graph/export")
async def export_graph():
    graph = RiskKnowledgeGraph()
    # ... build graph ...
    return graph.export_to_api_format()
```

## Validation

The API format should validate:
- All required fields present
- Node IDs are unique
- Edge source/target reference existing nodes
- Severity in range [0, 100]
- Likelihood in range [0.0, 1.0]
- Weight calculated correctly
