"""API routes for knowledge graph operations."""
from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict, Any
import json

from app.core.graph.knowledge_graph import (
    RiskKnowledgeGraph, NodeType, RelationshipType, GraphExporter
)


router = APIRouter()


@router.post("/graph/build")
async def build_graph(
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    use_neo4j: bool = False
) -> Dict[str, Any]:
    """
    Build a knowledge graph from nodes and edges.
    
    Request body:
    {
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
                "likelihood": 0.75
            }
        ],
        "use_neo4j": false
    }
    """
    try:
        graph = RiskKnowledgeGraph(use_neo4j=use_neo4j)
        
        # Add nodes
        for node_data in nodes:
            graph.add_node(
                node_id=node_data['id'],
                node_type=NodeType[node_data['type'].upper()],
                label=node_data['label'],
                properties=node_data.get('properties', {})
            )
        
        # Add edges
        for edge_data in edges:
            graph.add_edge(
                source_id=edge_data['source'],
                target_id=edge_data['target'],
                relationship=RelationshipType[edge_data['relationship']],
                severity=edge_data.get('severity', 0.0),
                likelihood=edge_data.get('likelihood', 0.0),
                properties=edge_data.get('properties', {})
            )
        
        # Export to API format
        return graph.export_to_api_format()
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/graph/{graph_id}/export")
async def export_graph(
    graph_id: str,
    format: str = "api"
) -> Dict[str, Any]:
    """
    Export graph in specified format.
    
    Formats: api, cytoscape, d3
    """
    # TODO: Load graph by ID from storage
    # For now, return example
    raise HTTPException(status_code=501, detail="Graph loading by ID not yet implemented")


@router.post("/graph/enrich-edge")
async def enrich_edge(
    source_id: str,
    target_id: str,
    relationship: str,
    severity: float,
    likelihood: float,
    graph_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enrich an edge with severity and likelihood.
    
    Request body:
    {
        "source_id": "threat_001",
        "target_id": "asset_001",
        "relationship": "AFFECTS",
        "severity": 85.0,
        "likelihood": 0.75,
        "graph_id": "optional"
    }
    """
    # TODO: Load graph by ID
    # For now, return example
    raise HTTPException(status_code=501, detail="Graph loading by ID not yet implemented")


@router.get("/graph/{graph_id}/nodes/{node_id}/neighbors")
async def get_neighbors(
    graph_id: str,
    node_id: str,
    relationship: Optional[str] = None
) -> Dict[str, Any]:
    """Get neighbors of a node."""
    # TODO: Implement
    raise HTTPException(status_code=501, detail="Not yet implemented")


@router.get("/graph/{graph_id}/paths")
async def find_paths(
    graph_id: str,
    source_id: str,
    target_id: str,
    max_length: int = 5
) -> Dict[str, Any]:
    """Find paths between two nodes."""
    # TODO: Implement
    raise HTTPException(status_code=501, detail="Not yet implemented")


@router.get("/graph/{graph_id}/centrality")
async def get_centrality(graph_id: str) -> Dict[str, float]:
    """Calculate node centrality metrics."""
    # TODO: Implement
    raise HTTPException(status_code=501, detail="Not yet implemented")
