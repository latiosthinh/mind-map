"""Core data models for memory nodes and edges."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import uuid4

from mind_map.core.types import NodeType, EdgeType


@dataclass
class Edge:
    """A relationship between two memory nodes."""
    
    source_id: str              # Source node ID
    target_id: str              # Target node ID
    edge_type: EdgeType         # Type of relationship
    weight: float = 1.0         # Connection strength (0-1)
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> dict:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "weight": self.weight,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Edge":
        return cls(
            source_id=data["source_id"],
            target_id=data["target_id"],
            edge_type=EdgeType(data["edge_type"]),
            weight=data.get("weight", 1.0),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.utcnow(),
        )


@dataclass
class MemoryNode:
    """A memory node in the brain hierarchy."""
    
    content: str                        # The actual content/text
    project_id: str                     # Which project this belongs to
    node_type: NodeType = NodeType.DETAIL
    feature: Optional[str] = None       # Feature name (level 2)
    file_ref: Optional[str] = None      # File reference (level 3)
    
    # Auto-generated
    id: str = field(default_factory=lambda: str(uuid4()))
    embedding: Optional[list[float]] = None
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # For graph traversal
    activation: float = 0.0             # Spreading activation score
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "content": self.content,
            "project_id": self.project_id,
            "node_type": self.node_type.value,
            "feature": self.feature,
            "file_ref": self.file_ref,
            "embedding": self.embedding,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MemoryNode":
        return cls(
            id=data["id"],
            content=data["content"],
            project_id=data["project_id"],
            node_type=NodeType(data["node_type"]),
            feature=data.get("feature"),
            file_ref=data.get("file_ref"),
            embedding=data.get("embedding"),
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.utcnow(),
            updated_at=datetime.fromisoformat(data["updated_at"]) if "updated_at" in data else datetime.utcnow(),
        )


@dataclass
class ThoughtChain:
    """Result of a think() operation - a chain of connected memories."""
    
    query: str
    project_id: str
    nodes: list[MemoryNode] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    
    @property
    def summary(self) -> str:
        """Get a text summary of the thought chain."""
        if not self.nodes:
            return "No relevant memories found."
        
        parts = []
        for node in self.nodes:
            prefix = f"[{node.node_type.value}]"
            if node.feature:
                prefix += f" {node.feature}"
            if node.file_ref:
                prefix += f" ({node.file_ref})"
            parts.append(f"{prefix}: {node.content}")
        
        return "\n→ ".join(parts)
