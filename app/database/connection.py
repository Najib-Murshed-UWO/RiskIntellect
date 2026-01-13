"""DuckDB database connection and initialization."""
import duckdb
import os
from pathlib import Path
from typing import Optional


class DatabaseManager:
    """Manages DuckDB connection and schema."""
    
    def __init__(self, db_path: str = "riskintellect.db"):
        """Initialize database connection.
        
        Args:
            db_path: Path to DuckDB database file
        """
        self.db_path = db_path
        self.conn: Optional[duckdb.DuckDBPyConnection] = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection and create schema."""
        # Create database directory if it doesn't exist
        db_dir = Path(self.db_path).parent
        if db_dir and not db_dir.exists():
            db_dir.mkdir(parents=True, exist_ok=True)
        
        # Connect to database
        self.conn = duckdb.connect(self.db_path)
        
        # Create tables
        self._create_schema()
    
    def _create_schema(self):
        """Create database schema."""
        # Raw data ingestion table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS raw_data (
                id VARCHAR PRIMARY KEY,
                source_type VARCHAR NOT NULL,
                content TEXT NOT NULL,
                metadata JSON,
                ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Risk insights table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS risk_insights (
                risk_id VARCHAR PRIMARY KEY,
                source_text TEXT NOT NULL,
                entities JSON,
                classification JSON,
                severity JSON,
                recommendations JSON,
                causal_links JSON,
                metadata JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Analysis jobs table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_jobs (
                job_id VARCHAR PRIMARY KEY,
                data_id VARCHAR,
                status VARCHAR NOT NULL,
                result_id VARCHAR,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)
    
    def get_connection(self) -> duckdb.DuckDBPyConnection:
        """Get database connection."""
        if self.conn is None:
            self._initialize_database()
        return self.conn
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None


# Global database instance
_db_manager: Optional[DatabaseManager] = None


def get_db() -> DatabaseManager:
    """Get global database manager instance."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
