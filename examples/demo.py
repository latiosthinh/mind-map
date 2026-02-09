"""
Example usage of the Mind Map memory system.

Run with: python examples/demo.py
"""

from mind_map.db.schema import init_schema
from mind_map.db.connection import init_db, DatabaseConfig
from mind_map.brain.memory import BrainMemory
from mind_map.core.types import NodeType, EdgeType


def main():
    # Initialize database (SQLite for demo)
    config = DatabaseConfig(sqlite_path="demo_brain.db", use_postgres=False)
    init_db(config)
    init_schema()
    
    # Create brain instance
    brain = BrainMemory()
    
    print("\n🧠 Mind Map Demo")
    print("=" * 50)
    
    # Store some memories for a project
    print("\n📝 Storing memories...")
    
    auth_id = brain.remember(
        "Authentication uses JWT tokens with RS256 signing",
        project="project_x",
        feature="auth",
        node_type=NodeType.DETAIL,
    )
    print(f"  ✓ Stored auth detail: {auth_id[:8]}...")
    
    config_id = brain.remember(
        "JWT tokens expire after 24 hours",
        project="project_x",
        feature="auth",
        file="jwt.config",
        node_type=NodeType.DETAIL,
    )
    print(f"  ✓ Stored config detail: {config_id[:8]}...")
    
    bug_id = brain.remember(
        "Token expiry bug caused by server clock drift",
        project="project_x",
        feature="auth",
        node_type=NodeType.CAUSE,
    )
    print(f"  ✓ Stored bug cause: {bug_id[:8]}...")
    
    fix_id = brain.remember(
        "Fixed by adding 5 minute clock tolerance",
        project="project_x",
        feature="auth",
        node_type=NodeType.FIX,
    )
    print(f"  ✓ Stored fix: {fix_id[:8]}...")
    
    # Create connections
    print("\n🔗 Creating connections...")
    brain.connect(bug_id, config_id, EdgeType.CAUSED_BY)
    brain.connect(fix_id, bug_id, EdgeType.FIXED_BY)
    print("  ✓ Connected: bug → caused_by → config")
    print("  ✓ Connected: fix → fixed_by → bug")
    
    # Think about a query
    print("\n🤔 Thinking: 'Why did login fail?'")
    thought = brain.think("why did login fail", project="project_x")
    
    print("\n📦 Thought chain:")
    print(thought.summary)
    
    # List what we know
    print("\n📋 Projects:", brain.list_projects())
    print("📋 Features in project_x:", brain.list_features("project_x"))
    
    print("\n✅ Demo complete!")


if __name__ == "__main__":
    main()
