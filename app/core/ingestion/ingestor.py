"""Data ingestion module for structured and unstructured data."""
import pandas as pd
import json
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.database.connection import get_db


class DataIngestor:
    """Handles ingestion of structured and unstructured data."""
    
    def __init__(self):
        self.db = get_db()
    
    def ingest_csv(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Ingest CSV file.
        
        Args:
            file_path: Path to CSV file
            metadata: Additional metadata
            
        Returns:
            Data ID
        """
        df = pd.read_csv(file_path)
        data_id = str(uuid.uuid4())
        
        # Convert DataFrame to JSON for storage
        content = df.to_json(orient='records')
        
        metadata = metadata or {}
        metadata.update({
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': df.columns.tolist()
        })
        
        self._store_data(data_id, 'csv', content, metadata)
        return data_id
    
    def ingest_json(self, file_path: Optional[str] = None, 
                   json_data: Optional[Dict | List] = None,
                   metadata: Optional[Dict[str, Any]] = None) -> str:
        """Ingest JSON data.
        
        Args:
            file_path: Path to JSON file (optional)
            json_data: Direct JSON data (optional)
            metadata: Additional metadata
            
        Returns:
            Data ID
        """
        data_id = str(uuid.uuid4())
        
        if file_path:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = json.dumps(json.load(f))
        elif json_data:
            content = json.dumps(json_data)
        else:
            raise ValueError("Either file_path or json_data must be provided")
        
        metadata = metadata or {}
        
        self._store_data(data_id, 'json', content, metadata)
        return data_id
    
    def ingest_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Ingest unstructured text data.
        
        Args:
            text: Text content
            metadata: Additional metadata
            
        Returns:
            Data ID
        """
        data_id = str(uuid.uuid4())
        
        metadata = metadata or {}
        metadata.update({
            'text_length': len(text),
            'word_count': len(text.split())
        })
        
        self._store_data(data_id, 'text', text, metadata)
        return data_id
    
    def _store_data(self, data_id: str, source_type: str, content: str, metadata: Dict[str, Any]):
        """Store data in database."""
        conn = self.db.get_connection()
        conn.execute("""
            INSERT INTO raw_data (id, source_type, content, metadata)
            VALUES (?, ?, ?, ?)
        """, [data_id, source_type, content, json.dumps(metadata)])
    
    def get_data(self, data_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve ingested data.
        
        Args:
            data_id: Data ID
            
        Returns:
            Data dictionary or None
        """
        conn = self.db.get_connection()
        result = conn.execute("""
            SELECT id, source_type, content, metadata, ingested_at
            FROM raw_data
            WHERE id = ?
        """, [data_id]).fetchone()
        
        if result:
            return {
                'id': result[0],
                'source_type': result[1],
                'content': result[2],
                'metadata': json.loads(result[3]) if result[3] else {},
                'ingested_at': result[4]
            }
        return None
