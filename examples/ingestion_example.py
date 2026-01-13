"""Example usage of the ingestion pipeline."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.ingestion.pipeline import IngestionPipeline
from app.core.ingestion.validators import IngestionValidator


def example_csv_ingestion():
    """Example: Ingest a CSV file."""
    print("=" * 60)
    print("Example 1: CSV File Ingestion")
    print("=" * 60)
    
    pipeline = IngestionPipeline()
    
    # Ingest CSV file
    result = pipeline.ingest_file(
        file_path="sample_data.csv",  # Replace with your CSV file
        metadata={
            "source": "example",
            "description": "Sample risk data"
        },
        normalize_columns=True,
        infer_schema=True
    )
    
    print(f"\nIngestion ID: {result['ingestion_id']}")
    print(f"Table Name: {result['table_name']}")
    print(f"Rows: {result['row_count']}")
    print(f"Columns: {result['column_count']}")
    print(f"\nColumn Names:")
    for col in result['columns']:
        print(f"  - {col}")
    
    print(f"\nSchema Summary:")
    if result['schema']:
        for col_name, col_info in result['schema']['columns'].items():
            print(f"  {col_name}:")
            print(f"    Type: {col_info['semantic_type']}")
            print(f"    Nullable: {col_info['nullable']}")
            print(f"    Null %: {col_info['null_percentage']:.2f}%")
    
    print(f"\nStatistics:")
    stats = result['statistics']
    print(f"  Memory Usage: {stats['memory_usage_mb']:.2f} MB")
    print(f"  Duplicate Rows: {stats['duplicate_rows']}")
    print(f"  Total Null Values: {stats['total_null_values']}")
    
    return result['ingestion_id']


def example_xlsx_ingestion():
    """Example: Ingest an XLSX file."""
    print("\n" + "=" * 60)
    print("Example 2: XLSX File Ingestion")
    print("=" * 60)
    
    pipeline = IngestionPipeline()
    
    # Ingest XLSX file
    result = pipeline.ingest_file(
        file_path="sample_data.xlsx",  # Replace with your XLSX file
        file_type="xlsx",
        metadata={
            "source": "excel_export",
            "sheet": "Sheet1"
        },
        normalize_columns=True,
        infer_schema=True
    )
    
    print(f"\nIngestion ID: {result['ingestion_id']}")
    print(f"File Type: {result['file_type']}")
    print(f"Rows: {result['row_count']}")
    print(f"Columns: {result['column_count']}")
    
    return result['ingestion_id']


def example_query_data(ingestion_id: str):
    """Example: Query ingested data."""
    print("\n" + "=" * 60)
    print("Example 3: Query Ingested Data")
    print("=" * 60)
    
    pipeline = IngestionPipeline()
    
    # Query all data (limited)
    df = pipeline.query_ingested_data(ingestion_id, limit=10)
    print(f"\nFirst 10 rows:")
    print(df.head(10))
    
    # Custom SQL query
    query = f"""
        SELECT * 
        FROM ingested_data_{ingestion_id.replace('-', '_')}
        WHERE risk_score > 7.0
        LIMIT 5
    """
    
    try:
        df_filtered = pipeline.query_ingested_data(ingestion_id, query=query)
        print(f"\nFiltered results (risk_score > 7.0):")
        print(df_filtered)
    except Exception as e:
        print(f"\nQuery error (expected if column doesn't exist): {e}")


def example_validation():
    """Example: Validate data before ingestion."""
    print("\n" + "=" * 60)
    print("Example 4: Data Validation")
    print("=" * 60)
    
    import pandas as pd
    
    validator = IngestionValidator()
    
    # Create sample DataFrame
    df = pd.DataFrame({
        'risk_id': [1, 2, 3],
        'risk_name': ['Risk A', 'Risk B', 'Risk C'],
        'severity': [7.5, 8.0, 6.5],
        'status': ['Active', 'Active', 'Resolved']
    })
    
    # Validate DataFrame
    is_valid, errors = validator.validate_dataframe(df)
    print(f"\nDataFrame Valid: {is_valid}")
    if errors:
        print(f"Errors: {errors}")
    
    # Data quality check
    quality = validator.validate_data_quality(df)
    print(f"\nData Quality Report:")
    print(f"  Null Percentage: {quality['null_percentage']:.2f}%")
    print(f"  Duplicate Rows: {quality['duplicate_rows']}")
    if quality['warnings']:
        print(f"  Warnings: {quality['warnings']}")


def example_get_ingestion_info(ingestion_id: str):
    """Example: Get ingestion information."""
    print("\n" + "=" * 60)
    print("Example 5: Get Ingestion Information")
    print("=" * 60)
    
    pipeline = IngestionPipeline()
    
    info = pipeline.get_ingestion_info(ingestion_id)
    if info:
        print(f"\nIngestion ID: {info['ingestion_id']}")
        print(f"Table Name: {info['table_name']}")
        print(f"File Type: {info['file_type']}")
        print(f"Row Count: {info['row_count']}")
        print(f"Column Count: {info['column_count']}")
        print(f"Ingested At: {info['ingested_at']}")
        
        if info['schema']:
            print(f"\nSchema Columns: {list(info['schema']['columns'].keys())}")


if __name__ == "__main__":
    # Note: These examples require actual CSV/XLSX files
    # Create sample files or update paths
    
    print("RiskIntellect Ingestion Pipeline Examples")
    print("=" * 60)
    
    # Example 1: CSV ingestion (uncomment when you have a CSV file)
    # ingestion_id = example_csv_ingestion()
    
    # Example 2: XLSX ingestion (uncomment when you have an XLSX file)
    # ingestion_id = example_xlsx_ingestion()
    
    # Example 3: Query data
    # example_query_data(ingestion_id)
    
    # Example 4: Validation
    example_validation()
    
    # Example 5: Get ingestion info
    # example_get_ingestion_info(ingestion_id)
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
