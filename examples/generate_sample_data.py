"""Generate sample CSV and XLSX files for testing ingestion pipeline."""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random


def generate_sample_csv():
    """Generate a sample CSV file for testing."""
    np.random.seed(42)
    random.seed(42)
    
    n_rows = 100
    
    data = {
        'Risk ID': [f'R{i:04d}' for i in range(1, n_rows + 1)],
        'Risk Name': [f'Risk {i}' for i in range(1, n_rows + 1)],
        'Category': random.choices(['Cyber', 'Financial', 'Operational', 'Compliance'], k=n_rows),
        'Severity Score': np.random.uniform(1.0, 10.0, n_rows).round(2),
        'Likelihood': np.random.uniform(1.0, 10.0, n_rows).round(2),
        'Impact': np.random.uniform(1.0, 10.0, n_rows).round(2),
        'Status': random.choices(['Active', 'Resolved', 'Mitigated', 'Pending'], k=n_rows),
        'Date Created': [(datetime.now() - timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d') 
                        for _ in range(n_rows)],
        'Owner': [f'Owner_{random.randint(1, 10)}' for _ in range(n_rows)],
        'Description': [f'Description for risk {i}' for i in range(1, n_rows + 1)],
        'Financial Impact': np.random.choice([None, None, None, 10000, 50000, 100000, 500000], n_rows),
        'Email': [f'user{i}@example.com' for i in range(1, n_rows + 1)],
    }
    
    df = pd.DataFrame(data)
    
    # Add some null values
    null_indices = random.sample(range(n_rows), 10)
    for idx in null_indices:
        col = random.choice(['Financial Impact', 'Description', 'Owner'])
        df.loc[idx, col] = None
    
    # Save to CSV
    df.to_csv('sample_data.csv', index=False)
    print(f"Generated sample_data.csv with {n_rows} rows")
    
    return df


def generate_sample_xlsx():
    """Generate a sample XLSX file for testing."""
    df = generate_sample_csv()
    
    # Save to XLSX
    df.to_excel('sample_data.xlsx', index=False, engine='openpyxl')
    print(f"Generated sample_data.xlsx with {len(df)} rows")
    
    return df


def generate_sample_with_special_chars():
    """Generate CSV with special characters in column names."""
    np.random.seed(42)
    
    data = {
        'Risk ID': ['R001', 'R002', 'R003'],
        'Risk Name (Primary)': ['Risk A', 'Risk B', 'Risk C'],
        'Severity Score %': [7.5, 8.0, 6.5],
        'Date Created': ['2024-01-15', '2024-01-16', '2024-01-17'],
        'Owner Email': ['user1@example.com', 'user2@example.com', 'user3@example.com'],
    }
    
    df = pd.DataFrame(data)
    df.to_csv('sample_special_chars.csv', index=False)
    print("Generated sample_special_chars.csv with special characters in column names")
    
    return df


if __name__ == "__main__":
    print("Generating sample data files...")
    print("=" * 60)
    
    # Generate CSV
    generate_sample_csv()
    
    # Generate XLSX
    generate_sample_xlsx()
    
    # Generate with special characters
    generate_sample_with_special_chars()
    
    print("=" * 60)
    print("Sample data files generated successfully!")
    print("\nFiles created:")
    print("  - sample_data.csv")
    print("  - sample_data.xlsx")
    print("  - sample_special_chars.csv")
