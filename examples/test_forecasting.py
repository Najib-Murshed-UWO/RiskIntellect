"""Test examples for risk forecasting with stock prices and ESG data."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from app.core.forecasting.forecaster import RiskForecaster
from app.core.forecasting.volatility import VolatilityAnalyzer
from app.core.forecasting.trend import TrendAnalyzer
import json


def example_1_stock_price_forecast():
    """Example 1: Forecast stock prices using Prophet."""
    print("=" * 80)
    print("Example 1: Stock Price Forecasting with Prophet")
    print("=" * 80)
    
    # Generate or load stock price data
    try:
        df = pd.read_csv("sample_stock_prices.csv")
    except FileNotFoundError:
        print("Generating sample stock price data...")
        from examples.generate_sample_time_series import generate_stock_price_data
        df = generate_stock_price_data("AAPL", days=365)
        df.to_csv("sample_stock_prices.csv", index=False)
    
    print(f"\nData loaded: {len(df)} rows")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"Price range: ${df['Price'].min():.2f} to ${df['Price'].max():.2f}")
    
    # Create forecaster
    forecaster = RiskForecaster(model_type="prophet")
    
    # Forecast
    result = forecaster.forecast(
        data=df,
        date_column="Date",
        value_column="Price",
        periods=30,  # Forecast 30 days ahead
        frequency="D",
        include_volatility=True,
        include_trend=True
    )
    
    print("\nForecast Results:")
    print(f"  Model: {result.model_used}")
    print(f"  Trend: {result.trend}")
    print(f"  Volatility: {result.volatility:.4f}")
    print(f"  Confidence: {result.confidence:.2%}")
    
    print("\nForecast Metrics:")
    for metric, value in result.metrics.items():
        print(f"  {metric.upper()}: {value:.4f}")
    
    print("\nFirst 5 Forecast Values:")
    for i in range(min(5, len(result.forecast_values))):
        print(f"  {result.forecast_dates[i]}: ${result.forecast_values[i]:.2f} "
              f"(95% CI: ${result.lower_bound[i]:.2f} - ${result.upper_bound[i]:.2f})")
    
    # Volatility analysis
    vol_analyzer = VolatilityAnalyzer()
    vol_regimes = vol_analyzer.identify_volatility_regimes(df['Price'])
    
    print("\nVolatility Analysis:")
    print(f"  Current Volatility: {vol_regimes['current_volatility']:.4f}")
    print(f"  Average Volatility: {vol_regimes['average_volatility']:.4f}")
    print(f"  Current Regime: {vol_regimes['current_regime']}")
    print(f"  High Vol Periods: {vol_regimes['high_vol_periods']}")
    print(f"  Low Vol Periods: {vol_regimes['low_vol_periods']}")
    
    # Calculate VaR
    var_95 = vol_analyzer.calculate_var(df['Price'], confidence_level=0.95)
    print(f"\n  Value at Risk (95%): {var_95:.4f} ({var_95*100:.2f}%)")
    
    return result


def example_2_esg_forecast():
    """Example 2: Forecast ESG scores using ARIMA."""
    print("\n" + "=" * 80)
    print("Example 2: ESG Score Forecasting with ARIMA")
    print("=" * 80)
    
    # Generate or load ESG data
    try:
        df = pd.read_csv("sample_esg_scores.csv")
    except FileNotFoundError:
        print("Generating sample ESG data...")
        from examples.generate_sample_time_series import generate_esg_risk_data
        df = generate_esg_risk_data(days=365)
        df.to_csv("sample_esg_scores.csv", index=False)
    
    print(f"\nData loaded: {len(df)} rows")
    print(f"ESG Score range: {df['ESG_Score'].min():.2f} to {df['ESG_Score'].max():.2f}")
    
    # Create forecaster with ARIMA
    forecaster = RiskForecaster(model_type="arima")
    
    # Forecast overall ESG score
    result = forecaster.forecast(
        data=df,
        date_column="Date",
        value_column="ESG_Score",
        periods=90,  # Forecast 90 days ahead
        frequency="D",
        include_volatility=True,
        include_trend=True
    )
    
    print("\nForecast Results:")
    print(f"  Model: {result.model_used}")
    print(f"  Trend: {result.trend}")
    print(f"  Volatility: {result.volatility:.4f}")
    
    print("\nForecast Metrics:")
    for metric, value in result.metrics.items():
        if metric != 'arima_order':
            print(f"  {metric.upper()}: {value:.4f}")
    if 'arima_order' in result.metrics:
        print(f"  ARIMA Order: {result.metrics['arima_order']}")
    
    # Trend analysis
    trend_analyzer = TrendAnalyzer()
    trend_strength = trend_analyzer.calculate_trend_strength(df['ESG_Score'])
    
    print("\nTrend Analysis:")
    print(f"  Trend Direction: {trend_strength['trend_direction']}")
    print(f"  Trend Strength: {trend_strength['trend_strength']}")
    print(f"  Slope: {trend_strength['slope']:.4f}")
    print(f"  R-squared: {trend_strength['r_squared']:.4f}")
    print(f"  P-value: {trend_strength['p_value']:.4f}")
    
    # Detect trend changes
    trend_changes = trend_analyzer.detect_trend_changes(df['ESG_Score'])
    print(f"\n  Trend Changes Detected: {len(trend_changes)}")
    for change in trend_changes[:3]:  # Show first 3
        print(f"    {change['date']}: {change['previous_trend']} -> {change['new_trend']}")
    
    return result


def example_3_risk_frequency_forecast():
    """Example 3: Forecast risk event frequency."""
    print("\n" + "=" * 80)
    print("Example 3: Risk Event Frequency Forecasting")
    print("=" * 80)
    
    # Generate or load risk frequency data
    try:
        df = pd.read_csv("sample_risk_frequency.csv")
    except FileNotFoundError:
        print("Generating sample risk frequency data...")
        from examples.generate_sample_time_series import generate_risk_frequency_data
        df = generate_risk_frequency_data(days=365)
        df.to_csv("sample_risk_frequency.csv", index=False)
    
    # Aggregate to weekly
    df['Date'] = pd.to_datetime(df['Date'])
    df_weekly = df.set_index('Date').resample('W').sum().reset_index()
    
    print(f"\nData loaded: {len(df_weekly)} weeks")
    print(f"Risk count range: {df_weekly['Risk_Count'].min()} to {df_weekly['Risk_Count'].max()}")
    
    # Forecast with Prophet
    forecaster = RiskForecaster(model_type="prophet")
    
    result = forecaster.forecast(
        data=df_weekly,
        date_column="Date",
        value_column="Risk_Count",
        periods=12,  # Forecast 12 weeks ahead
        frequency="W",
        include_volatility=True,
        include_trend=True
    )
    
    print("\nForecast Results:")
    print(f"  Model: {result.model_used}")
    print(f"  Trend: {result.trend}")
    print(f"  Volatility: {result.volatility:.4f}")
    
    print("\nNext 4 Weeks Forecast:")
    for i in range(min(4, len(result.forecast_values))):
        print(f"  {result.forecast_dates[i]}: {result.forecast_values[i]:.1f} risks "
              f"(95% CI: {result.lower_bound[i]:.1f} - {result.upper_bound[i]:.1f})")
    
    return result


def example_4_comparison_prophet_arima():
    """Example 4: Compare Prophet vs ARIMA."""
    print("\n" + "=" * 80)
    print("Example 4: Prophet vs ARIMA Comparison")
    print("=" * 80)
    
    # Load stock data
    try:
        df = pd.read_csv("sample_stock_prices.csv")
    except FileNotFoundError:
        from examples.generate_sample_time_series import generate_stock_price_data
        df = generate_stock_price_data("AAPL", days=365)
        df.to_csv("sample_stock_prices.csv", index=False)
    
    # Forecast with Prophet
    print("\n1. Prophet Forecast:")
    prophet_forecaster = RiskForecaster(model_type="prophet")
    prophet_result = prophet_forecaster.forecast(
        df, "Date", "Price", periods=30, frequency="D"
    )
    print(f"   RMSE: {prophet_result.metrics.get('rmse', 0):.4f}")
    print(f"   R-squared: {prophet_result.metrics.get('r_squared', 0):.4f}")
    print(f"   Trend: {prophet_result.trend}")
    
    # Forecast with ARIMA
    print("\n2. ARIMA Forecast:")
    arima_forecaster = RiskForecaster(model_type="arima")
    arima_result = arima_forecaster.forecast(
        df, "Date", "Price", periods=30, frequency="D"
    )
    print(f"   RMSE: {arima_result.metrics.get('rmse', 0):.4f}")
    print(f"   R-squared: {arima_result.metrics.get('r_squared', 0):.4f}")
    print(f"   Trend: {arima_result.trend}")
    
    # Compare
    print("\n3. Comparison:")
    if prophet_result.metrics.get('rmse', float('inf')) < arima_result.metrics.get('rmse', float('inf')):
        print("   Prophet has lower RMSE (better fit)")
    else:
        print("   ARIMA has lower RMSE (better fit)")


def example_5_comprehensive_analysis():
    """Example 5: Comprehensive risk metric analysis."""
    print("\n" + "=" * 80)
    print("Example 5: Comprehensive Risk Metric Analysis")
    print("=" * 80)
    
    # Load ESG data
    try:
        df = pd.read_csv("sample_esg_scores.csv")
    except FileNotFoundError:
        from examples.generate_sample_time_series import generate_esg_risk_data
        df = generate_esg_risk_data(days=365)
        df.to_csv("sample_esg_scores.csv", index=False)
    
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Analyze each ESG component
    components = ['ESG_Score', 'Environmental', 'Social', 'Governance']
    
    for component in components:
        print(f"\n{component} Analysis:")
        print("-" * 40)
        
        # Forecast
        forecaster = RiskForecaster(model_type="prophet")
        result = forecaster.forecast(
            df, "Date", component, periods=30, frequency="D"
        )
        
        # Volatility
        vol_analyzer = VolatilityAnalyzer()
        volatility = vol_analyzer.calculate_volatility(df[component])
        var_95 = vol_analyzer.calculate_var(df[component], 0.95)
        
        # Trend
        trend_analyzer = TrendAnalyzer()
        trend_strength = trend_analyzer.calculate_trend_strength(df[component])
        
        print(f"  Forecast Trend: {result.trend}")
        print(f"  Volatility: {volatility:.4f}")
        print(f"  VaR (95%): {var_95:.4f}")
        print(f"  Trend Strength: {trend_strength['trend_strength']}")
        print(f"  Next Forecast: {result.forecast_values[0]:.2f}")


if __name__ == "__main__":
    print("Risk Forecasting Examples")
    print("=" * 80)
    
    # Run examples
    try:
        example_1_stock_price_forecast()
        example_2_esg_forecast()
        example_3_risk_frequency_forecast()
        example_4_comparison_prophet_arima()
        example_5_comprehensive_analysis()
    except ImportError as e:
        print(f"\nError: {e}")
        print("\nPlease install required packages:")
        print("  pip install prophet statsmodels scipy")
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
