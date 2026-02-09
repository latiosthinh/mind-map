"""Node and Edge type enums for the memory hierarchy."""

from enum import Enum


class NodeType(str, Enum):
    """Types of memory nodes in the hierarchy."""
    
    PROJECT = "project"      # Level 1: Project scope
    FEATURE = "feature"      # Level 2: Feature/module
    FILE = "file"            # Level 3: File reference
    DETAIL = "detail"        # Level 4: Implementation detail
    DECISION = "decision"    # Decision made
    CAUSE = "cause"          # Root cause
    EFFECT = "effect"        # Effect/outcome
    FIX = "fix"              # Applied fix


class EdgeType(str, Enum):
    """Types of relationships between nodes."""
    
    # Hierarchical
    CONTAINS = "contains"           # Parent contains child
    BELONGS_TO = "belongs_to"       # Child belongs to parent
    
    # Causal
    CAUSED_BY = "caused_by"         # Effect caused by cause
    LEADS_TO = "leads_to"           # Cause leads to effect
    
    # Semantic
    RELATES_TO = "relates_to"       # General relation
    SIMILAR_TO = "similar_to"       # Semantic similarity
    REFERENCES = "references"       # References another node
    
    # Temporal
    BEFORE = "before"
    AFTER = "after"
    
    # Work
    FIXED_BY = "fixed_by"           # Issue fixed by solution
    IMPLEMENTS = "implements"       # Implements a decision
