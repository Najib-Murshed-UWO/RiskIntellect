"""Validation functions for data ingestion."""
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple


class IngestionValidator:
    """Validates data during ingestion."""
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Validate DataFrame structure.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check if empty
        if df.empty:
            errors.append("DataFrame is empty")
            return False, errors
        
        # Check for columns
        if len(df.columns) == 0:
            errors.append("DataFrame has no columns")
            return False, errors
        
        # Check for duplicate column names
        if df.columns.duplicated().any():
            duplicates = df.columns[df.columns.duplicated()].tolist()
            errors.append(f"Duplicate column names found: {duplicates}")
        
        # Check for all-null columns
        all_null_cols = df.columns[df.isna().all()].tolist()
        if all_null_cols:
            errors.append(f"Columns with all null values: {all_null_cols}")
        
        is_valid = len(errors) == 0
        return is_valid, errors
    
    @staticmethod
    def validate_file_size(file_path: str, max_size_mb: float = 100) -> Tuple[bool, Optional[str]]:
        """Validate file size.
        
        Args:
            file_path: Path to file
            max_size_mb: Maximum file size in MB
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        from pathlib import Path
        file_size_mb = Path(file_path).stat().st_size / (1024 * 1024)
        
        if file_size_mb > max_size_mb:
            return False, f"File size ({file_size_mb:.2f} MB) exceeds maximum ({max_size_mb} MB)"
        
        return True, None
    
    @staticmethod
    def validate_row_count(df: pd.DataFrame, min_rows: int = 1, max_rows: Optional[int] = None) -> Tuple[bool, Optional[str]]:
        """Validate row count.
        
        Args:
            df: DataFrame to validate
            min_rows: Minimum number of rows
            max_rows: Maximum number of rows (None for no limit)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        row_count = len(df)
        
        if row_count < min_rows:
            return False, f"Row count ({row_count}) is less than minimum ({min_rows})"
        
        if max_rows and row_count > max_rows:
            return False, f"Row count ({row_count}) exceeds maximum ({max_rows})"
        
        return True, None
    
    @staticmethod
    def validate_column_types(df: pd.DataFrame, required_columns: Optional[Dict[str, type]] = None) -> Tuple[bool, List[str]]:
        """Validate column types.
        
        Args:
            df: DataFrame to validate
            required_columns: Dictionary of column_name: expected_type
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        if required_columns:
            for col_name, expected_type in required_columns.items():
                if col_name not in df.columns:
                    errors.append(f"Required column '{col_name}' not found")
                    continue
                
                actual_type = df[col_name].dtype
                if not pd.api.types.is_dtype_equal(actual_type, expected_type):
                    errors.append(
                        f"Column '{col_name}' has type {actual_type}, expected {expected_type}"
                    )
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
        """Perform data quality checks.
        
        Returns:
            Dictionary with quality metrics
        """
        quality_report = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'null_percentage': float(df.isna().sum().sum() / (len(df) * len(df.columns)) * 100),
            'duplicate_rows': int(df.duplicated().sum()),
            'duplicate_percentage': float(df.duplicated().sum() / len(df) * 100),
            'columns_with_high_null_rate': [],
            'warnings': []
        }
        
        # Check for columns with high null rate (>50%)
        for col in df.columns:
            null_rate = df[col].isna().sum() / len(df) * 100
            if null_rate > 50:
                quality_report['columns_with_high_null_rate'].append({
                    'column': col,
                    'null_rate': float(null_rate)
                })
        
        # Warnings
        if quality_report['null_percentage'] > 20:
            quality_report['warnings'].append("High overall null percentage")
        
        if quality_report['duplicate_percentage'] > 10:
            quality_report['warnings'].append("High duplicate row percentage")
        
        return quality_report
