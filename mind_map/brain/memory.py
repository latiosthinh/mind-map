"""Main BrainMemory class - the core API for the memory system."""

import json
from datetime import datetime
from typing import Optional

from mind_map.core.models import MemoryNode, Edge, ThoughtChain
from mind_map.core.types import NodeType, EdgeType
from mind_map.db.connection import get_db, DatabaseConnection
from mind_map.brain.embeddings import get_embedder, cosine_similarity


class BrainMemory:
    """
    A brain-like memory system for AI agents.
    
    Stores memories in a hierarchical structure: Project → Feature → File → Detail
    Retrieves memories through vector search + graph traversal.
    """
    
    def __init__(self, db: DatabaseConnection = None):
        self.db = db or get_db()
        self.embedder = get_embedder()
    
    def remember(
        self,
        content: str,
        project: str,
        feature: str = None,
        file: str = None,
        node_type: NodeType | str = NodeType.DETAIL,
        metadata: dict = None,
    ) -> str:
        """
        Store a memory in the brain.
        
        Args:
            content: The text content to remember
            project: Project ID this memory belongs to
            feature: Optional feature/module name
            file: Optional file reference
            node_type: Type of memory node
            metadata: Additional metadata
            
        Returns:
            The ID of the created memory node
        """
        if isinstance(node_type, str):
            node_type = NodeType(node_type)
        
        # Create the memory node
        node = MemoryNode(
            content=content,
            project_id=project,
            feature=feature,
            file_ref=file,
            node_type=node_type,
            metadata=metadata or {},
        )
        
        # Generate embedding
        node.embedding = self.embedder.embed(content)
        
        # Store in database
        self._store_node(node)
        
        return node.id
    
    def think(
        self,
        query: str,
        project: str,
        top_k: int = 5,
        depth: int = 2,
    ) -> ThoughtChain:
        """
        Think about a query - find relevant memories through the hierarchy.
        
        Args:
            query: What to think about
            project: Which project to scope the search to
            top_k: Number of top similar memories to find
            depth: How deep to traverse graph connections
            
        Returns:
            ThoughtChain with relevant memories and their connections
        """
        # Generate query embedding
        query_embedding = self.embedder.embed(query)
        
        # Find similar nodes within the project
        similar_nodes = self._vector_search(query_embedding, project, top_k)
        
        # Expand through graph connections
        expanded_nodes, edges = self._graph_expand(similar_nodes, depth)
        
        return ThoughtChain(
            query=query,
            project_id=project,
            nodes=expanded_nodes,
            edges=edges,
        )
    
    def connect(
        self,
        source_id: str,
        target_id: str,
        relationship: EdgeType | str,
        weight: float = 1.0,
        metadata: dict = None,
    ) -> None:
        """
        Create a relationship between two memories.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            relationship: Type of relationship
            weight: Connection strength (0-1)
            metadata: Additional edge metadata
        """
        if isinstance(relationship, str):
            relationship = EdgeType(relationship)
        
        edge = Edge(
            source_id=source_id,
            target_id=target_id,
            edge_type=relationship,
            weight=weight,
            metadata=metadata or {},
        )
        
        self._store_edge(edge)
    
    def forget(self, node_id: str) -> bool:
        """
        Remove a memory and its connections.
        
        Args:
            node_id: ID of the memory to forget
            
        Returns:
            True if memory was deleted, False if not found
        """
        # Delete edges first (cascading would handle this, but be explicit)
        self.db.execute_write(
            "DELETE FROM edges WHERE source_id = ? OR target_id = ?",
            (node_id, node_id)
        )
        
        # Delete node
        rows = self.db.execute_write(
            "DELETE FROM nodes WHERE id = ?",
            (node_id,)
        )
        
        return rows > 0
    
    def get_node(self, node_id: str) -> Optional[MemoryNode]:
        """Get a specific memory node by ID."""
        result = self.db.execute_one(
            "SELECT * FROM nodes WHERE id = ?",
            (node_id,)
        )
        
        if result:
            return self._row_to_node(result)
        return None
    
    def list_projects(self) -> list[str]:
        """List all projects in the brain."""
        results = self.db.execute(
            "SELECT DISTINCT project_id FROM nodes ORDER BY project_id"
        )
        return [r["project_id"] for r in results]
    
    def list_features(self, project: str) -> list[str]:
        """List all features in a project."""
        results = self.db.execute(
            "SELECT DISTINCT feature FROM nodes WHERE project_id = ? AND feature IS NOT NULL ORDER BY feature",
            (project,)
        )
        return [r["feature"] for r in results]
    
    # ===== Private Methods =====
    
    def _store_node(self, node: MemoryNode) -> None:
        """Store a node in the database."""
        embedding_blob = json.dumps(node.embedding) if node.embedding else None
        metadata_json = json.dumps(node.metadata)
        
        self.db.execute_write(
            """
            INSERT INTO nodes (id, content, project_id, node_type, feature, file_ref, embedding, metadata, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                node.id,
                node.content,
                node.project_id,
                node.node_type.value,
                node.feature,
                node.file_ref,
                embedding_blob,
                metadata_json,
                node.created_at.isoformat(),
                node.updated_at.isoformat(),
            )
        )
    
    def _store_edge(self, edge: Edge) -> None:
        """Store an edge in the database."""
        metadata_json = json.dumps(edge.metadata)
        
        self.db.execute_write(
            """
            INSERT INTO edges (source_id, target_id, edge_type, weight, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                edge.source_id,
                edge.target_id,
                edge.edge_type.value,
                edge.weight,
                metadata_json,
                edge.created_at.isoformat(),
            )
        )
    
    def _vector_search(self, query_embedding: list[float], project: str, top_k: int) -> list[MemoryNode]:
        """Find similar nodes using vector search."""
        # For SQLite, we do in-memory cosine similarity
        # For PostgreSQL, we'd use pgvector operators
        
        results = self.db.execute(
            "SELECT * FROM nodes WHERE project_id = ?",
            (project,)
        )
        
        # Calculate similarities
        scored_nodes = []
        for row in results:
            node = self._row_to_node(row)
            if node.embedding:
                similarity = cosine_similarity(query_embedding, node.embedding)
                node.activation = similarity
                scored_nodes.append((similarity, node))
        
        # Sort by similarity and return top_k
        scored_nodes.sort(key=lambda x: x[0], reverse=True)
        return [node for _, node in scored_nodes[:top_k]]
    
    def _graph_expand(self, nodes: list[MemoryNode], depth: int) -> tuple[list[MemoryNode], list[Edge]]:
        """Expand nodes through graph connections."""
        if depth == 0 or not nodes:
            return nodes, []
        
        all_nodes = {node.id: node for node in nodes}
        all_edges = []
        frontier = [node.id for node in nodes]
        
        for _ in range(depth):
            if not frontier:
                break
            
            # Find connected nodes
            placeholders = ",".join("?" * len(frontier))
            results = self.db.execute(
                f"SELECT * FROM edges WHERE source_id IN ({placeholders}) OR target_id IN ({placeholders})",
                tuple(frontier) + tuple(frontier)
            )
            
            new_frontier = []
            for row in results:
                edge = self._row_to_edge(row)
                all_edges.append(edge)
                
                # Add connected nodes
                for node_id in [edge.source_id, edge.target_id]:
                    if node_id not in all_nodes:
                        node = self.get_node(node_id)
                        if node:
                            all_nodes[node_id] = node
                            new_frontier.append(node_id)
            
            frontier = new_frontier
        
        return list(all_nodes.values()), all_edges
    
    def _row_to_node(self, row: dict) -> MemoryNode:
        """Convert a database row to a MemoryNode."""
        embedding = json.loads(row["embedding"]) if row.get("embedding") else None
        metadata = json.loads(row.get("metadata", "{}"))
        
        return MemoryNode(
            id=row["id"],
            content=row["content"],
            project_id=row["project_id"],
            node_type=NodeType(row["node_type"]),
            feature=row.get("feature"),
            file_ref=row.get("file_ref"),
            embedding=embedding,
            metadata=metadata,
            created_at=datetime.fromisoformat(row["created_at"]) if row.get("created_at") else datetime.utcnow(),
            updated_at=datetime.fromisoformat(row["updated_at"]) if row.get("updated_at") else datetime.utcnow(),
        )
    
    def _row_to_edge(self, row: dict) -> Edge:
        """Convert a database row to an Edge."""
        metadata = json.loads(row.get("metadata", "{}"))
        
        return Edge(
            source_id=row["source_id"],
            target_id=row["target_id"],
            edge_type=EdgeType(row["edge_type"]),
            weight=row.get("weight", 1.0),
            metadata=metadata,
            created_at=datetime.fromisoformat(row["created_at"]) if row.get("created_at") else datetime.utcnow(),
        )
