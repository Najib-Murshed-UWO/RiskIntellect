"""Knowledge graph for risk entities using NetworkX and Neo4j."""
import networkx as nx
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum
import json
import uuid
from datetime import datetime


class NodeType(str, Enum):
    """Node types in the knowledge graph."""
    ASSET = "Asset"
    THREAT = "Threat"
    CONTROL = "Control"
    RISK = "Risk"
    VULNERABILITY = "Vulnerability"


class RelationshipType(str, Enum):
    """Relationship types between nodes."""
    CAUSES = "CAUSES"
    AFFECTS = "AFFECTS"
    MITIGATES = "MITIGATES"
    DEPENDS_ON = "DEPENDS_ON"
    TRIGGERS = "TRIGGERS"
    EXPLOITS = "EXPLOITS"
    PROTECTS = "PROTECTS"
    CORRELATES_WITH = "CORRELATES_WITH"
    CONTAINS = "CONTAINS"


@dataclass
class GraphNode:
    """Graph node representation."""
    id: str
    type: NodeType
    label: str
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'type': self.type.value,
            'label': self.label,
            'properties': self.properties
        }


@dataclass
class GraphEdge:
    """Graph edge representation with severity and likelihood."""
    source: str
    target: str
    relationship: RelationshipType
    severity: float = 0.0  # 0-100
    likelihood: float = 0.0  # 0.0-1.0
    weight: float = 1.0  # Edge weight
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'source': self.source,
            'target': self.target,
            'relationship': self.relationship.value,
            'severity': self.severity,
            'likelihood': self.likelihood,
            'weight': self.weight,
            'properties': self.properties
        }


class RiskKnowledgeGraph:
    """
    Knowledge graph for risk entities.
    
    Supports both NetworkX (in-memory) and Neo4j (persistent) backends.
    """
    
    def __init__(self, use_neo4j: bool = False, neo4j_uri: Optional[str] = None):
        """
        Initialize knowledge graph.
        
        Args:
            use_neo4j: Use Neo4j backend (default: False, uses NetworkX)
            neo4j_uri: Neo4j connection URI (if using Neo4j)
        """
        self.use_neo4j = use_neo4j
        self.graph_id = str(uuid.uuid4())
        
        if use_neo4j:
            self._init_neo4j(neo4j_uri)
        else:
            # Use NetworkX for in-memory graph
            self.graph = nx.MultiDiGraph()  # Directed multigraph
            self.node_registry: Dict[str, GraphNode] = {}
            self.edge_registry: List[GraphEdge] = []
    
    def _init_neo4j(self, uri: Optional[str]):
        """Initialize Neo4j connection (placeholder)."""
        # TODO: Implement Neo4j connection
        # from neo4j import GraphDatabase
        # self.driver = GraphDatabase.driver(uri or "bolt://localhost:7687", auth=("neo4j", "password"))
        # self.session = self.driver.session()
        pass
    
    def add_node(
        self,
        node_id: str,
        node_type: NodeType,
        label: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> GraphNode:
        """
        Add a node to the graph.
        
        Args:
            node_id: Unique node identifier
            node_type: Type of node (Asset, Threat, Control, etc.)
            label: Human-readable label
            properties: Additional node properties
            
        Returns:
            GraphNode object
        """
        node = GraphNode(
            id=node_id,
            type=node_type,
            label=label,
            properties=properties or {}
        )
        
        if self.use_neo4j:
            self._add_node_neo4j(node)
        else:
            # Add to NetworkX graph
            self.graph.add_node(
                node_id,
                type=node_type.value,
                label=label,
                **node.properties
            )
            self.node_registry[node_id] = node
        
        return node
    
    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relationship: RelationshipType,
        severity: float = 0.0,
        likelihood: float = 0.0,
        weight: Optional[float] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> GraphEdge:
        """
        Add an edge to the graph with severity and likelihood.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            relationship: Type of relationship
            severity: Severity score (0-100)
            likelihood: Likelihood probability (0.0-1.0)
            weight: Edge weight (default: calculated from severity and likelihood)
            properties: Additional edge properties
            
        Returns:
            GraphEdge object
        """
        # Calculate weight if not provided
        if weight is None:
            weight = (severity / 100.0) * likelihood
        
        edge = GraphEdge(
            source=source_id,
            target=target_id,
            relationship=relationship,
            severity=severity,
            likelihood=likelihood,
            weight=weight,
            properties=properties or {}
        )
        
        if self.use_neo4j:
            self._add_edge_neo4j(edge)
        else:
            # Add to NetworkX graph
            self.graph.add_edge(
                source_id,
                target_id,
                relationship=relationship.value,
                severity=severity,
                likelihood=likelihood,
                weight=weight,
                **edge.properties
            )
            self.edge_registry.append(edge)
        
        return edge
    
    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Get node by ID."""
        if self.use_neo4j:
            return self._get_node_neo4j(node_id)
        else:
            return self.node_registry.get(node_id)
    
    def get_edges(
        self,
        node_id: Optional[str] = None,
        relationship: Optional[RelationshipType] = None
    ) -> List[GraphEdge]:
        """Get edges, optionally filtered by node or relationship."""
        if self.use_neo4j:
            return self._get_edges_neo4j(node_id, relationship)
        else:
            edges = self.edge_registry
            if node_id:
                edges = [e for e in edges if e.source == node_id or e.target == node_id]
            if relationship:
                edges = [e for e in edges if e.relationship == relationship]
            return edges
    
    def enrich_edge(
        self,
        source_id: str,
        target_id: str,
        relationship: RelationshipType,
        severity: float,
        likelihood: float
    ) -> Optional[GraphEdge]:
        """
        Enrich an existing edge with severity and likelihood.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            relationship: Relationship type
            severity: Severity score (0-100)
            likelihood: Likelihood probability (0.0-1.0)
            
        Returns:
            Updated GraphEdge or None if edge doesn't exist
        """
        if self.use_neo4j:
            return self._enrich_edge_neo4j(source_id, target_id, relationship, severity, likelihood)
        else:
            # Find edge in NetworkX
            if self.graph.has_edge(source_id, target_id):
                # Update edge attributes
                edge_data = self.graph[source_id][target_id]
                # NetworkX multigraph can have multiple edges, update all matching
                for key in edge_data:
                    if edge_data[key].get('relationship') == relationship.value:
                        edge_data[key]['severity'] = severity
                        edge_data[key]['likelihood'] = likelihood
                        edge_data[key]['weight'] = (severity / 100.0) * likelihood
                
                # Update in registry
                for edge in self.edge_registry:
                    if (edge.source == source_id and 
                        edge.target == target_id and 
                        edge.relationship == relationship):
                        edge.severity = severity
                        edge.likelihood = likelihood
                        edge.weight = (severity / 100.0) * likelihood
                        return edge
            
            return None
    
    def get_neighbors(
        self,
        node_id: str,
        relationship: Optional[RelationshipType] = None
    ) -> List[GraphNode]:
        """Get neighboring nodes."""
        if self.use_neo4j:
            return self._get_neighbors_neo4j(node_id, relationship)
        else:
            neighbors = []
            if node_id in self.graph:
                # Get all neighbors
                neighbor_ids = list(self.graph.neighbors(node_id))
                
                # Filter by relationship if specified
                if relationship:
                    neighbor_ids = [
                        nid for nid in neighbor_ids
                        if any(
                            self.graph[node_id][nid][key].get('relationship') == relationship.value
                            for key in self.graph[node_id][nid]
                        )
                    ]
                
                neighbors = [self.node_registry[nid] for nid in neighbor_ids if nid in self.node_registry]
            
            return neighbors
    
    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_length: int = 5
    ) -> List[List[str]]:
        """Find all paths between two nodes."""
        if self.use_neo4j:
            return self._find_paths_neo4j(source_id, target_id, max_length)
        else:
            try:
                paths = list(nx.all_simple_paths(self.graph, source_id, target_id, cutoff=max_length))
                return paths
            except nx.NetworkXNoPath:
                return []
    
    def calculate_centrality(self) -> Dict[str, float]:
        """Calculate node centrality metrics."""
        if self.use_neo4j:
            return self._calculate_centrality_neo4j()
        else:
            # Calculate various centrality measures
            centrality = {}
            
            # Degree centrality
            degree_centrality = nx.degree_centrality(self.graph)
            
            # Betweenness centrality
            try:
                betweenness = nx.betweenness_centrality(self.graph)
            except:
                betweenness = {}
            
            # PageRank
            try:
                pagerank = nx.pagerank(self.graph)
            except:
                pagerank = {}
            
            # Combine metrics
            for node_id in self.graph.nodes():
                centrality[node_id] = {
                    'degree': degree_centrality.get(node_id, 0.0),
                    'betweenness': betweenness.get(node_id, 0.0),
                    'pagerank': pagerank.get(node_id, 0.0)
                }
            
            return centrality
    
    def export_to_api_format(self) -> Dict[str, Any]:
        """
        Export graph to API format.
        
        Returns:
            Dictionary with nodes, edges, and metadata in API format
        """
        if self.use_neo4j:
            return self._export_neo4j_to_api()
        else:
            # Export NetworkX graph
            nodes = [node.to_dict() for node in self.node_registry.values()]
            edges = [edge.to_dict() for edge in self.edge_registry]
            
            # Calculate statistics
            stats = {
                'total_nodes': len(nodes),
                'total_edges': len(edges),
                'node_types': {},
                'relationship_types': {},
                'avg_severity': 0.0,
                'avg_likelihood': 0.0
            }
            
            # Count node types
            for node in nodes:
                node_type = node['type']
                stats['node_types'][node_type] = stats['node_types'].get(node_type, 0) + 1
            
            # Count relationship types and calculate averages
            total_severity = 0.0
            total_likelihood = 0.0
            for edge in edges:
                rel_type = edge['relationship']
                stats['relationship_types'][rel_type] = stats['relationship_types'].get(rel_type, 0) + 1
                total_severity += edge['severity']
                total_likelihood += edge['likelihood']
            
            if edges:
                stats['avg_severity'] = total_severity / len(edges)
                stats['avg_likelihood'] = total_likelihood / len(edges)
            
            return {
                'graph_id': self.graph_id,
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'backend': 'networkx' if not self.use_neo4j else 'neo4j',
                    'directed': True,
                    'multigraph': True
                },
                'statistics': stats,
                'nodes': nodes,
                'edges': edges
            }
    
    def export_to_json(self) -> str:
        """Export graph to JSON string."""
        data = self.export_to_api_format()
        return json.dumps(data, indent=2, default=str)
    
    # Neo4j methods (placeholders)
    def _add_node_neo4j(self, node: GraphNode):
        """Add node to Neo4j (placeholder)."""
        # TODO: Implement Neo4j node creation
        # query = """
        # CREATE (n:Node {id: $id, type: $type, label: $label})
        # SET n += $properties
        # RETURN n
        # """
        # self.session.run(query, id=node.id, type=node.type.value, 
        #                  label=node.label, properties=node.properties)
        pass
    
    def _add_edge_neo4j(self, edge: GraphEdge):
        """Add edge to Neo4j (placeholder)."""
        # TODO: Implement Neo4j edge creation
        # query = """
        # MATCH (a {id: $source}), (b {id: $target})
        # CREATE (a)-[r:RELATIONSHIP {type: $rel_type, severity: $severity, 
        #                              likelihood: $likelihood, weight: $weight}]->(b)
        # SET r += $properties
        # RETURN r
        # """
        # self.session.run(query, source=edge.source, target=edge.target,
        #                  rel_type=edge.relationship.value, severity=edge.severity,
        #                  likelihood=edge.likelihood, weight=edge.weight,
        #                  properties=edge.properties)
        pass
    
    def _get_node_neo4j(self, node_id: str) -> Optional[GraphNode]:
        """Get node from Neo4j (placeholder)."""
        # TODO: Implement Neo4j node retrieval
        return None
    
    def _get_edges_neo4j(
        self,
        node_id: Optional[str],
        relationship: Optional[RelationshipType]
    ) -> List[GraphEdge]:
        """Get edges from Neo4j (placeholder)."""
        # TODO: Implement Neo4j edge retrieval
        return []
    
    def _enrich_edge_neo4j(
        self,
        source_id: str,
        target_id: str,
        relationship: RelationshipType,
        severity: float,
        likelihood: float
    ) -> Optional[GraphEdge]:
        """Enrich edge in Neo4j (placeholder)."""
        # TODO: Implement Neo4j edge update
        return None
    
    def _get_neighbors_neo4j(
        self,
        node_id: str,
        relationship: Optional[RelationshipType]
    ) -> List[GraphNode]:
        """Get neighbors from Neo4j (placeholder)."""
        # TODO: Implement Neo4j neighbor query
        return []
    
    def _find_paths_neo4j(
        self,
        source_id: str,
        target_id: str,
        max_length: int
    ) -> List[List[str]]:
        """Find paths in Neo4j (placeholder)."""
        # TODO: Implement Neo4j path finding
        return []
    
    def _calculate_centrality_neo4j(self) -> Dict[str, float]:
        """Calculate centrality in Neo4j (placeholder)."""
        # TODO: Implement Neo4j centrality using graph algorithms
        return {}
    
    def _export_neo4j_to_api(self) -> Dict[str, Any]:
        """Export Neo4j graph to API format (placeholder)."""
        # TODO: Implement Neo4j export
        return {}


class GraphExporter:
    """Utility class for exporting graphs in various formats."""
    
    @staticmethod
    def to_cytoscape(graph: RiskKnowledgeGraph) -> Dict[str, Any]:
        """Export to Cytoscape.js format."""
        api_data = graph.export_to_api_format()
        
        elements = {
            'nodes': [],
            'edges': []
        }
        
        # Convert nodes
        for node in api_data['nodes']:
            elements['nodes'].append({
                'data': {
                    'id': node['id'],
                    'label': node['label'],
                    'type': node['type'],
                    **node['properties']
                }
            })
        
        # Convert edges
        for edge in api_data['edges']:
            elements['edges'].append({
                'data': {
                    'id': f"{edge['source']}_{edge['target']}_{edge['relationship']}",
                    'source': edge['source'],
                    'target': edge['target'],
                    'relationship': edge['relationship'],
                    'severity': edge['severity'],
                    'likelihood': edge['likelihood'],
                    'weight': edge['weight'],
                    **edge['properties']
                }
            })
        
        return {
            'elements': elements,
            'metadata': api_data['metadata'],
            'statistics': api_data['statistics']
        }
    
    @staticmethod
    def to_d3_force(graph: RiskKnowledgeGraph) -> Dict[str, Any]:
        """Export to D3.js force-directed graph format."""
        api_data = graph.export_to_api_format()
        
        return {
            'nodes': api_data['nodes'],
            'links': [
                {
                    'source': edge['source'],
                    'target': edge['target'],
                    'relationship': edge['relationship'],
                    'severity': edge['severity'],
                    'likelihood': edge['likelihood'],
                    'weight': edge['weight'],
                    **edge['properties']
                }
                for edge in api_data['edges']
            ],
            'metadata': api_data['metadata'],
            'statistics': api_data['statistics']
        }
    
    @staticmethod
    def to_graphml(graph: RiskKnowledgeGraph) -> str:
        """Export to GraphML format (XML)."""
        # TODO: Implement GraphML export
        # Would use networkx.write_graphml() if using NetworkX
        return ""
