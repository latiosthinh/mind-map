"""Database configuration and connection management."""

import os
from dataclasses import dataclass
from typing import Optional
from contextlib import contextmanager

# Try to import psycopg2, fall back to sqlite for MVP
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

import sqlite3


@dataclass
class DatabaseConfig:
    """Database configuration."""
    
    # PostgreSQL settings (production)
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "mind_map"
    postgres_user: str = "postgres"
    postgres_password: str = ""
    
    # SQLite settings (MVP/development)
    sqlite_path: str = "mind_map.db"
    
    # Mode
    use_postgres: bool = False
    
    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Load config from environment variables."""
        return cls(
            postgres_host=os.getenv("MINDMAP_DB_HOST", "localhost"),
            postgres_port=int(os.getenv("MINDMAP_DB_PORT", "5432")),
            postgres_db=os.getenv("MINDMAP_DB_NAME", "mind_map"),
            postgres_user=os.getenv("MINDMAP_DB_USER", "postgres"),
            postgres_password=os.getenv("MINDMAP_DB_PASSWORD", ""),
            sqlite_path=os.getenv("MINDMAP_SQLITE_PATH", "mind_map.db"),
            use_postgres=os.getenv("MINDMAP_USE_POSTGRES", "false").lower() == "true",
        )


class DatabaseConnection:
    """Database connection manager supporting SQLite (MVP) and PostgreSQL (production)."""
    
    def __init__(self, config: Optional[DatabaseConfig] = None):
        self.config = config or DatabaseConfig.from_env()
        self._connection = None
    
    @contextmanager
    def get_connection(self):
        """Get a database connection."""
        if self.config.use_postgres and HAS_POSTGRES:
            conn = psycopg2.connect(
                host=self.config.postgres_host,
                port=self.config.postgres_port,
                dbname=self.config.postgres_db,
                user=self.config.postgres_user,
                password=self.config.postgres_password,
                cursor_factory=RealDictCursor,
            )
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            # SQLite mode
            conn = sqlite3.connect(self.config.sqlite_path)
            conn.row_factory = sqlite3.Row
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
    
    def execute(self, query: str, params: tuple = None):
        """Execute a query and return results."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            try:
                results = cursor.fetchall()
                return [dict(row) for row in results]
            except Exception:
                return []
    
    def execute_one(self, query: str, params: tuple = None):
        """Execute a query and return single result."""
        results = self.execute(query, params)
        return results[0] if results else None
    
    def execute_write(self, query: str, params: tuple = None) -> int:
        """Execute a write query and return affected rows."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.rowcount


# Global connection instance
_db: Optional[DatabaseConnection] = None


def get_db() -> DatabaseConnection:
    """Get the global database connection."""
    global _db
    if _db is None:
        _db = DatabaseConnection()
    return _db


def init_db(config: Optional[DatabaseConfig] = None):
    """Initialize the database with a specific config."""
    global _db
    _db = DatabaseConnection(config)
    return _db
