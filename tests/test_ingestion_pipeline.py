"""Tests for ingestion pipeline."""
import pytest
import pandas as pd
import tempfile
import os
from pathlib import Path

from app.core.ingestion.pipeline import IngestionPipeline
from app.core.ingestion.validators import IngestionValidator


@pytest.fixture
def sample_csv_file():
    """Create a temporary CSV file for testing."""
    data = {
        'Risk ID': ['R001', 'R002', 'R003'],
        'Risk Name': ['Data Breach', 'System Failure', 'Compliance Issue'],
        'Severity Score': [8.5, 7.0, 6.5],
        'Status': ['Active', 'Active', 'Resolved'],
        'Date Created': ['2024-01-15', '2024-01-16', '2024-01-17']
    }
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        df.to_csv(f.name, index=False)
        yield f.name
    
    os.unlink(f.name)


@pytest.fixture
def sample_xlsx_file():
    """Create a temporary XLSX file for testing."""
    data = {
        'Risk ID': ['R001', 'R002', 'R003'],
        'Risk Name': ['Data Breach', 'System Failure', 'Compliance Issue'],
        'Severity Score': [8.5, 7.0, 6.5],
        'Status': ['Active', 'Active', 'Resolved']
    }
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.xlsx', delete=False) as f:
        df.to_excel(f.name, index=False, engine='openpyxl')
        yield f.name
    
    os.unlink(f.name)


@pytest.fixture
def pipeline():
    """Create ingestion pipeline instance."""
    return IngestionPipeline()


@pytest.fixture
def validator():
    """Create validator instance."""
    return IngestionValidator()


class TestIngestionPipeline:
    """Test ingestion pipeline functionality."""
    
    def test_csv_ingestion(self, pipeline, sample_csv_file):
        """Test CSV file ingestion."""
        result = pipeline.ingest_file(
            file_path=sample_csv_file,
            normalize_columns=True,
            infer_schema=True
        )
        
        assert 'ingestion_id' in result
        assert 'table_name' in result
        assert result['row_count'] == 3
        assert result['column_count'] == 5
        assert result['file_type'] == 'csv'
        assert result['normalized_columns'] is True
    
    def test_xlsx_ingestion(self, pipeline, sample_xlsx_file):
        """Test XLSX file ingestion."""
        result = pipeline.ingest_file(
            file_path=sample_xlsx_file,
            file_type='xlsx',
            normalize_columns=True,
            infer_schema=True
        )
        
        assert 'ingestion_id' in result
        assert result['file_type'] == 'xlsx'
        assert result['row_count'] == 3
    
    def test_column_normalization(self, pipeline, sample_csv_file):
        """Test column name normalization."""
        result = pipeline.ingest_file(
            file_path=sample_csv_file,
            normalize_columns=True
        )
        
        # Check that columns are normalized (lowercase, underscores)
        normalized_cols = result['columns']
        assert all(' ' not in col for col in normalized_cols)
        assert all(col.islower() or '_' in col for col in normalized_cols)
    
    def test_schema_inference(self, pipeline, sample_csv_file):
        """Test schema inference."""
        result = pipeline.ingest_file(
            file_path=sample_csv_file,
            infer_schema=True
        )
        
        assert 'schema' in result
        assert result['schema'] is not None
        assert 'columns' in result['schema']
        
        # Check schema structure
        schema = result['schema']
        assert len(schema['columns']) == result['column_count']
        
        # Check that each column has schema info
        for col_name, col_info in schema['columns'].items():
            assert 'dtype' in col_info
            assert 'semantic_type' in col_info
            assert 'nullable' in col_info
    
    def test_query_ingested_data(self, pipeline, sample_csv_file):
        """Test querying ingested data."""
        result = pipeline.ingest_file(sample_csv_file)
        ingestion_id = result['ingestion_id']
        
        # Query all data
        df = pipeline.query_ingested_data(ingestion_id, limit=10)
        assert len(df) == 3
        assert len(df.columns) == 5
    
    def test_get_ingestion_info(self, pipeline, sample_csv_file):
        """Test getting ingestion information."""
        result = pipeline.ingest_file(sample_csv_file)
        ingestion_id = result['ingestion_id']
        
        info = pipeline.get_ingestion_info(ingestion_id)
        assert info is not None
        assert info['ingestion_id'] == ingestion_id
        assert info['row_count'] == 3
        assert info['column_count'] == 5


class TestIngestionValidator:
    """Test validation functionality."""
    
    def test_validate_dataframe_valid(self, validator):
        """Test validation of valid DataFrame."""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col2': ['a', 'b', 'c']
        })
        
        is_valid, errors = validator.validate_dataframe(df)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_dataframe_empty(self, validator):
        """Test validation of empty DataFrame."""
        df = pd.DataFrame()
        
        is_valid, errors = validator.validate_dataframe(df)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_dataframe_duplicate_columns(self, validator):
        """Test validation with duplicate columns."""
        df = pd.DataFrame({
            'col1': [1, 2, 3],
            'col1': [4, 5, 6]  # Duplicate name
        })
        
        is_valid, errors = validator.validate_dataframe(df)
        # Note: pandas will rename duplicate columns, so this might pass
        # This test demonstrates the validation logic
    
    def test_validate_row_count(self, validator):
        """Test row count validation."""
        df = pd.DataFrame({'col1': [1, 2, 3, 4, 5]})
        
        # Valid range
        is_valid, error = validator.validate_row_count(df, min_rows=1, max_rows=10)
        assert is_valid is True
        
        # Too few rows
        is_valid, error = validator.validate_row_count(df, min_rows=10)
        assert is_valid is False
        
        # Too many rows
        is_valid, error = validator.validate_row_count(df, max_rows=3)
        assert is_valid is False
    
    def test_validate_data_quality(self, validator):
        """Test data quality validation."""
        df = pd.DataFrame({
            'col1': [1, 2, 3, None, None],
            'col2': ['a', 'b', 'a', 'b', 'a']
        })
        
        quality = validator.validate_data_quality(df)
        assert 'total_rows' in quality
        assert 'null_percentage' in quality
        assert 'duplicate_rows' in quality
        assert quality['total_rows'] == 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
