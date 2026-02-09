"""Database schema definitions and migrations."""

from mind_map.db.connection import get_db, DatabaseConnection


SQLITE_SCHEMA = """
-- Memory nodes table
CREATE TABLE IF NOT EXISTS nodes (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    project_id TEXT NOT NULL,
    node_type TEXT NOT NULL DEFAULT 'detail',
    feature TEXT,
    file_ref TEXT,
    embedding BLOB,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- Edges table (relationships)
CREATE TABLE IF NOT EXISTS edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    edge_type TEXT NOT NULL,
    weight REAL DEFAULT 1.0,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (source_id) REFERENCES nodes(id) ON DELETE CASCADE,
    FOREIGN KEY (target_id) REFERENCES nodes(id) ON DELETE CASCADE
);

-- Indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_nodes_project ON nodes(project_id);
CREATE INDEX IF NOT EXISTS idx_nodes_project_feature ON nodes(project_id, feature);
CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(node_type);
CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id);
CREATE INDEX IF NOT EXISTS idx_edges_type ON edges(edge_type);
"""

POSTGRES_SCHEMA = """
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Memory nodes table
CREATE TABLE IF NOT EXISTS nodes (
    id UUID PRIMARY KEY,
    content TEXT NOT NULL,
    project_id TEXT NOT NULL,
    node_type TEXT NOT NULL DEFAULT 'detail',
    feature TEXT,
    file_ref TEXT,
    embedding vector(384),  -- sentence-transformers default dimension
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Edges table (relationships)
CREATE TABLE IF NOT EXISTS edges (
    id SERIAL PRIMARY KEY,
    source_id UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    target_id UUID NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
    edge_type TEXT NOT NULL,
    weight REAL DEFAULT 1.0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_nodes_project ON nodes(project_id);
CREATE INDEX IF NOT EXISTS idx_nodes_project_feature ON nodes(project_id, feature);
CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(node_type);
CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id);
CREATE INDEX IF NOT EXISTS idx_edges_type ON edges(edge_type);

-- Vector similarity index (using IVFFlat for large datasets)
CREATE INDEX IF NOT EXISTS idx_nodes_embedding ON nodes 
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
"""


def init_schema(db: DatabaseConnection = None):
    """Initialize the database schema."""
    db = db or get_db()
    
    if db.config.use_postgres:
        schema = POSTGRES_SCHEMA
    else:
        schema = SQLITE_SCHEMA
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        # SQLite requires executing statements one by one
        if not db.config.use_postgres:
            for statement in schema.split(';'):
                statement = statement.strip()
                if statement:
                    cursor.execute(statement)
        else:
            cursor.execute(schema)
    
    print(f"✅ Database schema initialized ({'PostgreSQL' if db.config.use_postgres else 'SQLite'})")


def drop_schema(db: DatabaseConnection = None):
    """Drop all tables (for testing/reset)."""
    db = db or get_db()
    
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS edges")
        cursor.execute("DROP TABLE IF EXISTS nodes")
    
    print("⚠️ Database schema dropped")


if __name__ == "__main__":
    init_schema()
