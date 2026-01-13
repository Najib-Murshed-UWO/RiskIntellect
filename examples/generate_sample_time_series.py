"""Generate sample time series data for stock prices and ESG metrics."""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_stock_price_data(
    symbol: str = "AAPL",
    days: int = 365,
    start_price: float = 150.0,
    volatility: float = 0.02
) -> pd.DataFrame:
    """
    Generate synthetic stock price time series.
    
    Args:
        symbol: Stock symbol
        days: Number of days
        start_price: Starting price
        volatility: Daily volatility
        
    Returns:
        DataFrame with Date and Price columns
    """
    dates = pd.date_range(
        start=datetime.now() - timedelta(days=days),
        end=datetime.now(),
        freq='D'
    )
    
    # Generate random walk with drift
    np.random.seed(42)
    returns = np.random.normal(0.001, volatility, len(dates))  # Daily returns
    prices = [start_price]
    
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    df = pd.DataFrame({
        'Date': dates,
        'Price': prices,
        'Symbol': symbol
    })
    
    return df


def generate_esg_risk_data(
    days: int = 365,
    base_score: float = 50.0
) -> pd.DataFrame:
    """
    Generate synthetic ESG risk score time series.
    
    Args:
        days: Number of days
        base_score: Base ESG score (0-100)
        
    Returns:
        DataFrame with Date and ESG_Score columns
    """
    dates = pd.date_range(
        start=datetime.now() - timedelta(days=days),
        end=datetime.now(),
        freq='D'
    )
    
    np.random.seed(42)
    
    # Generate trend with noise
    trend = np.linspace(0, 10, len(dates))  # Improving trend
    noise = np.random.normal(0, 5, len(dates))
    seasonal = 3 * np.sin(2 * np.pi * np.arange(len(dates)) / 365)  # Annual seasonality
    
    scores = base_score + trend + noise + seasonal
    scores = np.clip(scores, 0, 100)  # Keep in valid range
    
    df = pd.DataFrame({
        'Date': dates,
        'ESG_Score': scores,
        'Environmental': base_score + trend * 0.3 + noise * 0.5,
        'Social': base_score + trend * 0.4 + noise * 0.5,
        'Governance': base_score + trend * 0.3 + noise * 0.5
    })
    
    # Clip to valid range
    for col in ['Environmental', 'Social', 'Governance']:
        df[col] = np.clip(df[col], 0, 100)
    
    return df


def generate_risk_frequency_data(
    days: int = 365,
    base_frequency: float = 5.0
) -> pd.DataFrame:
    """
    Generate synthetic risk event frequency time series.
    
    Args:
        days: Number of days
        base_frequency: Base number of risks per period
        
    Returns:
        DataFrame with Date and Risk_Count columns
    """
    dates = pd.date_range(
        start=datetime.now() - timedelta(days=days),
        end=datetime.now(),
        freq='D'
    )
    
    np.random.seed(42)
    
    # Generate Poisson-like distribution with trend
    trend = np.linspace(0, 2, len(dates))
    lambda_param = base_frequency + trend
    risk_counts = np.random.poisson(lambda_param)
    
    df = pd.DataFrame({
        'Date': dates,
        'Risk_Count': risk_counts
    })
    
    return df


if __name__ == "__main__":
    print("Generating sample time series data...")
    print("=" * 60)
    
    # Generate stock price data
    stock_data = generate_stock_price_data("AAPL", days=365)
    stock_data.to_csv("sample_stock_prices.csv", index=False)
    print(f"Generated stock_price_data.csv: {len(stock_data)} rows")
    print(f"  Date range: {stock_data['Date'].min()} to {stock_data['Date'].max()}")
    print(f"  Price range: ${stock_data['Price'].min():.2f} to ${stock_data['Price'].max():.2f}")
    
    # Generate ESG data
    esg_data = generate_esg_risk_data(days=365)
    esg_data.to_csv("sample_esg_scores.csv", index=False)
    print(f"\nGenerated sample_esg_scores.csv: {len(esg_data)} rows")
    print(f"  ESG Score range: {esg_data['ESG_Score'].min():.2f} to {esg_data['ESG_Score'].max():.2f}")
    
    # Generate risk frequency data
    risk_freq_data = generate_risk_frequency_data(days=365)
    risk_freq_data.to_csv("sample_risk_frequency.csv", index=False)
    print(f"\nGenerated sample_risk_frequency.csv: {len(risk_freq_data)} rows")
    print(f"  Risk count range: {risk_freq_data['Risk_Count'].min()} to {risk_freq_data['Risk_Count'].max()}")
    
    print("\n" + "=" * 60)
    print("Sample data files generated successfully!")
