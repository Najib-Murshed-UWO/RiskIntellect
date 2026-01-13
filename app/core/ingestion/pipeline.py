"""Advanced data ingestion pipeline with schema inference and normalization."""
import pandas as pd
import numpy as np
import re
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

from app.database.connection import get_db


class IngestionPipeline:
    """Advanced ingestion pipeline for CSV and XLSX files."""
    
    def __init__(self):
        """Initialize ingestion pipeline."""
        self.db = get_db()
        self._ensure_ingestion_table()
    
    def ingest_file(
        self,
        file_path: str,
        file_type: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        normalize_columns: bool = True,
        infer_schema: bool = True
    ) -> Dict[str, Any]:
        """Ingest CSV or XLSX file with schema inference and normalization.
        
        Args:
            file_path: Path to the file
            file_type: File type ('csv' or 'xlsx'), auto-detected if None
            metadata: Additional metadata
            normalize_columns: Whether to normalize column names
            infer_schema: Whether to infer and store schema
            
        Returns:
            Dictionary with ingestion_id, schema, statistics, and normalized DataFrame info
        """
        # Detect file type
        if file_type is None:
            file_type = self._detect_file_type(file_path)
        
        if file_type not in ['csv', 'xlsx', 'xls']:
            raise ValueError(f"Unsupported file type: {file_type}")
        
        # Read file into DataFrame
        df = self._read_file(file_path, file_type)
        
        if df.empty:
            raise ValueError("File is empty or could not be parsed")
        
        # Normalize column names
        if normalize_columns:
            df = self._normalize_columns(df)
        
        # Infer schema
        schema = None
        if infer_schema:
            schema = self._infer_schema(df)
        
        # Generate ingestion ID
        ingestion_id = str(uuid.uuid4())
        
        # Store in DuckDB
        table_name = self._store_in_duckdb(ingestion_id, df, file_type, schema, metadata)
        
        # Calculate statistics
        statistics = self._calculate_statistics(df, schema)
        
        return {
            'ingestion_id': ingestion_id,
            'table_name': table_name,
            'file_type': file_type,
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': df.columns.tolist(),
            'normalized_columns': normalize_columns,
            'schema': schema,
            'statistics': statistics,
            'metadata': metadata or {},
            'ingested_at': datetime.now().isoformat()
        }
    
    def _read_file(self, file_path: str, file_type: str) -> pd.DataFrame:
        """Read file into DataFrame."""
        try:
            if file_type == 'csv':
                # Try different encodings
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                for encoding in encodings:
                    try:
                        df = pd.read_csv(
                            file_path,
                            encoding=encoding,
                            low_memory=False,
                            na_values=['', 'NULL', 'null', 'None', 'N/A', 'n/a']
                        )
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    raise ValueError("Could not decode CSV file with any encoding")
            
            elif file_type in ['xlsx', 'xls']:
                # Read first sheet by default
                df = pd.read_excel(
                    file_path,
                    engine='openpyxl' if file_type == 'xlsx' else 'xlrd',
                    na_values=['', 'NULL', 'null', 'None', 'N/A', 'n/a']
                )
            
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error reading file: {str(e)}")
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names to consistent format.
        
        Normalization steps:
        1. Convert to lowercase
        2. Replace spaces and special chars with underscores
        3. Remove leading/trailing underscores
        4. Handle duplicates
        5. Ensure valid Python identifiers
        """
        df = df.copy()
        normalized_names = []
        name_counts = {}
        
        for col in df.columns:
            # Convert to string and lowercase
            normalized = str(col).lower().strip()
            
            # Replace spaces and special characters with underscores
            normalized = re.sub(r'[^\w\s]', '_', normalized)
            normalized = re.sub(r'\s+', '_', normalized)
            
            # Remove multiple consecutive underscores
            normalized = re.sub(r'_+', '_', normalized)
            
            # Remove leading/trailing underscores
            normalized = normalized.strip('_')
            
            # Handle empty names
            if not normalized:
                normalized = 'unnamed_column'
            
            # Ensure it starts with a letter or underscore
            if normalized and normalized[0].isdigit():
                normalized = f'col_{normalized}'
            
            # Handle duplicates
            if normalized in name_counts:
                name_counts[normalized] += 1
                normalized = f"{normalized}_{name_counts[normalized]}"
            else:
                name_counts[normalized] = 0
            
            normalized_names.append(normalized)
        
        df.columns = normalized_names
        return df
    
    def _infer_schema(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Infer schema from DataFrame.
        
        Returns:
            Dictionary with column names, types, nullability, and sample values
        """
        schema = {
            'columns': {},
            'total_rows': len(df),
            'inferred_at': datetime.now().isoformat()
        }
        
        for col in df.columns:
            col_info = {
                'original_name': col,
                'dtype': str(df[col].dtype),
                'pandas_dtype': df[col].dtype.name,
                'nullable': df[col].isna().any(),
                'null_count': int(df[col].isna().sum()),
                'null_percentage': float(df[col].isna().sum() / len(df) * 100),
                'unique_count': int(df[col].nunique()),
                'sample_values': self._get_sample_values(df[col])
            }
            
            # Infer semantic type
            col_info['semantic_type'] = self._infer_semantic_type(df[col])
            
            # Add statistics for numeric columns
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info['statistics'] = {
                    'min': float(df[col].min()) if not df[col].isna().all() else None,
                    'max': float(df[col].max()) if not df[col].isna().all() else None,
                    'mean': float(df[col].mean()) if not df[col].isna().all() else None,
                    'median': float(df[col].median()) if not df[col].isna().all() else None,
                    'std': float(df[col].std()) if not df[col].isna().all() else None
                }
            
            # Add statistics for datetime columns
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                col_info['date_range'] = {
                    'min': str(df[col].min()) if not df[col].isna().all() else None,
                    'max': str(df[col].max()) if not df[col].isna().all() else None
                }
            
            schema['columns'][col] = col_info
        
        return schema
    
    def _infer_semantic_type(self, series: pd.Series) -> str:
        """Infer semantic type of a column."""
        # Check for datetime
        if pd.api.types.is_datetime64_any_dtype(series):
            return 'datetime'
        
        # Check for numeric
        if pd.api.types.is_numeric_dtype(series):
            if pd.api.types.is_integer_dtype(series):
                return 'integer'
            else:
                return 'float'
        
        # Check for boolean
        if series.dtype == bool or series.dtype.name == 'bool':
            return 'boolean'
        
        # Check for categorical (low cardinality strings)
        if series.dtype == 'object':
            unique_ratio = series.nunique() / len(series) if len(series) > 0 else 0
            if unique_ratio < 0.1 and series.nunique() < 50:
                return 'categorical'
            
            # Check for potential date strings
            if self._looks_like_date(series):
                return 'date_string'
            
            # Check for email
            if self._looks_like_email(series):
                return 'email'
            
            # Check for URL
            if self._looks_like_url(series):
                return 'url'
            
            return 'string'
        
        return 'unknown'
    
    def _looks_like_date(self, series: pd.Series) -> bool:
        """Check if series contains date-like strings."""
        sample = series.dropna().head(10)
        if len(sample) == 0:
            return False
        
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
        ]
        
        matches = sum(1 for val in sample if any(re.match(pattern, str(val)) for pattern in date_patterns))
        return matches / len(sample) > 0.7
    
    def _looks_like_email(self, series: pd.Series) -> bool:
        """Check if series contains email addresses."""
        sample = series.dropna().head(10)
        if len(sample) == 0:
            return False
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        matches = sum(1 for val in sample if re.match(email_pattern, str(val)))
        return matches / len(sample) > 0.7
    
    def _looks_like_url(self, series: pd.Series) -> bool:
        """Check if series contains URLs."""
        sample = series.dropna().head(10)
        if len(sample) == 0:
            return False
        
        url_pattern = r'https?://[^\s]+'
        matches = sum(1 for val in sample if re.match(url_pattern, str(val)))
        return matches / len(sample) > 0.7
    
    def _get_sample_values(self, series: pd.Series, n: int = 5) -> List[Any]:
        """Get sample non-null values from series."""
        non_null = series.dropna()
        if len(non_null) == 0:
            return []
        
        sample = non_null.head(n).tolist()
        # Convert to JSON-serializable types
        return [str(v) if not isinstance(v, (int, float, str, bool)) else v for v in sample]
    
    def _store_in_duckdb(
        self,
        ingestion_id: str,
        df: pd.DataFrame,
        file_type: str,
        schema: Optional[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]]
    ) -> str:
        """Store DataFrame in DuckDB.
        
        Returns:
            Table name in DuckDB
        """
        conn = self.db.get_connection()
        table_name = f"ingested_data_{ingestion_id.replace('-', '_')}"
        
        # Register DataFrame with DuckDB
        conn.register(table_name, df)
        
        # Create permanent table
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} AS
            SELECT * FROM {table_name}
        """)
        
        # Store metadata
        metadata_json = json.dumps({
            'file_type': file_type,
            'schema': schema,
            'metadata': metadata or {},
            'ingested_at': datetime.now().isoformat()
        })
        
        # Update ingestion tracking table
        conn.execute("""
            INSERT INTO ingestion_tracking (
                ingestion_id, table_name, file_type, row_count, 
                column_count, schema_json, metadata_json, ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            ingestion_id,
            table_name,
            file_type,
            len(df),
            len(df.columns),
            json.dumps(schema) if schema else None,
            metadata_json,
            datetime.now()
        ])
        
        return table_name
    
    def _calculate_statistics(
        self,
        df: pd.DataFrame,
        schema: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate ingestion statistics."""
        stats = {
            'row_count': len(df),
            'column_count': len(df.columns),
            'memory_usage_mb': float(df.memory_usage(deep=True).sum() / 1024 / 1024),
            'duplicate_rows': int(df.duplicated().sum()),
            'total_null_values': int(df.isna().sum().sum()),
            'columns_with_nulls': int((df.isna().sum() > 0).sum())
        }
        
        if schema:
            numeric_cols = [col for col, info in schema['columns'].items() 
                           if info['semantic_type'] in ['integer', 'float']]
            categorical_cols = [col for col, info in schema['columns'].items() 
                              if info['semantic_type'] == 'categorical']
            
            stats['numeric_columns'] = len(numeric_cols)
            stats['categorical_columns'] = len(categorical_cols)
            stats['text_columns'] = len([col for col, info in schema['columns'].items() 
                                        if info['semantic_type'] == 'string'])
        
        return stats
    
    def _detect_file_type(self, file_path: str) -> str:
        """Detect file type from extension."""
        ext = Path(file_path).suffix.lower()
        type_mapping = {
            '.csv': 'csv',
            '.xlsx': 'xlsx',
            '.xls': 'xls'
        }
        return type_mapping.get(ext, 'csv')
    
    def _ensure_ingestion_table(self):
        """Ensure ingestion tracking table exists."""
        conn = self.db.get_connection()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_tracking (
                ingestion_id VARCHAR PRIMARY KEY,
                table_name VARCHAR NOT NULL,
                file_type VARCHAR NOT NULL,
                row_count INTEGER NOT NULL,
                column_count INTEGER NOT NULL,
                schema_json JSON,
                metadata_json JSON,
                ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    
    def query_ingested_data(
        self,
        ingestion_id: str,
        query: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """Query ingested data from DuckDB.
        
        Args:
            ingestion_id: Ingestion ID
            query: SQL query (if None, returns all data)
            limit: Maximum rows to return
            
        Returns:
            DataFrame with query results
        """
        conn = self.db.get_connection()
        
        # Get table name
        result = conn.execute("""
            SELECT table_name FROM ingestion_tracking
            WHERE ingestion_id = ?
        """, [ingestion_id]).fetchone()
        
        if not result:
            raise ValueError(f"Ingestion ID {ingestion_id} not found")
        
        table_name = result[0]
        
        # Build query
        if query:
            sql = query
        else:
            sql = f"SELECT * FROM {table_name}"
            if limit:
                sql += f" LIMIT {limit}"
        
        # Execute query
        result_df = conn.execute(sql).df()
        return result_df
    
    def get_ingestion_info(self, ingestion_id: str) -> Optional[Dict[str, Any]]:
        """Get ingestion information."""
        conn = self.db.get_connection()
        result = conn.execute("""
            SELECT 
                ingestion_id, table_name, file_type, row_count,
                column_count, schema_json, metadata_json, ingested_at
            FROM ingestion_tracking
            WHERE ingestion_id = ?
        """, [ingestion_id]).fetchone()
        
        if not result:
            return None
        
        return {
            'ingestion_id': result[0],
            'table_name': result[1],
            'file_type': result[2],
            'row_count': result[3],
            'column_count': result[4],
            'schema': json.loads(result[5]) if result[5] else None,
            'metadata': json.loads(result[6]) if result[6] else None,
            'ingested_at': result[7].isoformat() if result[7] else None
        }
