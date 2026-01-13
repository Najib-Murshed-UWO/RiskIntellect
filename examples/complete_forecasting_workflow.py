"""Complete forecasting workflow example."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from app.core.forecasting.forecaster import RiskForecaster
from app.core.forecasting.volatility import VolatilityAnalyzer
from app.core.forecasting.trend import TrendAnalyzer
import json


def complete_stock_analysis():
    """Complete analysis workflow for stock prices."""
    print("=" * 80)
    print("Complete Stock Price Risk Analysis Workflow")
    print("=" * 80)
    
    # Load or generate data
    try:
        df = pd.read_csv("sample_stock_prices.csv")
    except FileNotFoundError:
        from examples.generate_sample_time_series import generate_stock_price_data
        df = generate_stock_price_data("AAPL", days=365)
        df.to_csv("sample_stock_prices.csv", index=False)
    
    df['Date'] = pd.to_datetime(df['Date'])
    
    print(f"\n1. Data Overview:")
    print(f"   Rows: {len(df)}")
    print(f"   Date Range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"   Price Range: ${df['Price'].min():.2f} to ${df['Price'].max():.2f}")
    
    # 2. Volatility Analysis
    print(f"\n2. Volatility Analysis:")
    vol_analyzer = VolatilityAnalyzer()
    
    # Standard volatility
    std_vol = vol_analyzer.calculate_volatility(df['Price'], method="std")
    print(f"   Standard Deviation: {std_vol:.4f}")
    
    # EWM volatility
    ewm_vol = vol_analyzer.calculate_volatility(df['Price'], method="ewm")
    print(f"   EWM Volatility (annualized): {ewm_vol:.4f}")
    
    # Volatility regimes
    regimes = vol_analyzer.identify_volatility_regimes(df['Price'])
    print(f"   Current Regime: {regimes['current_regime']}")
    print(f"   Average Volatility: {regimes['average_volatility']:.4f}")
    
    # Risk metrics
    var_95 = vol_analyzer.calculate_var(df['Price'], 0.95)
    cvar_95 = vol_analyzer.calculate_cvar(df['Price'], 0.95)
    print(f"   VaR (95%): {var_95:.4f} ({var_95*100:.2f}%)")
    print(f"   CVaR (95%): {cvar_95:.4f} ({cvar_95*100:.2f}%)")
    
    # 3. Trend Analysis
    print(f"\n3. Trend Analysis:")
    trend_analyzer = TrendAnalyzer()
    
    trend = trend_analyzer.analyze_trend(df['Price'])
    print(f"   Trend Direction: {trend}")
    
    strength = trend_analyzer.calculate_trend_strength(df['Price'])
    print(f"   Trend Strength: {strength['trend_strength']}")
    print(f"   Slope: {strength['slope']:.4f}")
    print(f"   R-squared: {strength['r_squared']:.4f}")
    print(f"   P-value: {strength['p_value']:.4f}")
    
    changes = trend_analyzer.detect_trend_changes(df['Price'])
    print(f"   Trend Changes: {len(changes)}")
    
    # 4. Forecasting
    print(f"\n4. Forecasting:")
    forecaster = RiskForecaster(model_type="prophet")
    
    result = forecaster.forecast(
        data=df,
        date_column="Date",
        value_column="Price",
        periods=30,
        frequency="D",
        include_volatility=True,
        include_trend=True
    )
    
    print(f"   Model: {result.model_used}")
    print(f"   Forecast Trend: {result.trend}")
    print(f"   Forecast Volatility: {result.volatility:.4f}")
    print(f"   Confidence: {result.confidence:.2%}")
    
    print(f"\n   Forecast Metrics:")
    for metric, value in result.metrics.items():
        print(f"     {metric.upper()}: {value:.4f}")
    
    print(f"\n   Next 5 Days Forecast:")
    for i in range(5):
        print(f"     {result.forecast_dates[i]}: ${result.forecast_values[i]:.2f} "
              f"(95% CI: ${result.lower_bound[i]:.2f} - ${result.upper_bound[i]:.2f})")
    
    # 5. Risk Assessment
    print(f"\n5. Risk Assessment:")
    current_price = df['Price'].iloc[-1]
    forecast_price = result.forecast_values[0]
    price_change = forecast_price - current_price
    price_change_pct = (price_change / current_price) * 100
    
    print(f"   Current Price: ${current_price:.2f}")
    print(f"   Forecasted Price (next day): ${forecast_price:.2f}")
    print(f"   Expected Change: ${price_change:.2f} ({price_change_pct:+.2f}%)")
    
    # Risk level based on volatility and trend
    if regimes['current_regime'] == 'high' and trend == 'decreasing':
        risk_level = "HIGH"
    elif regimes['current_regime'] == 'high' or trend == 'decreasing':
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
    
    print(f"   Risk Level: {risk_level}")
    
    return result


def complete_esg_analysis():
    """Complete analysis workflow for ESG scores."""
    print("\n" + "=" * 80)
    print("Complete ESG Score Risk Analysis Workflow")
    print("=" * 80)
    
    # Load or generate data
    try:
        df = pd.read_csv("sample_esg_scores.csv")
    except FileNotFoundError:
        from examples.generate_sample_time_series import generate_esg_risk_data
        df = generate_esg_risk_data(days=365)
        df.to_csv("sample_esg_scores.csv", index=False)
    
    df['Date'] = pd.to_datetime(df['Date'])
    
    print(f"\n1. ESG Data Overview:")
    print(f"   Rows: {len(df)}")
    print(f"   Overall ESG Score Range: {df['ESG_Score'].min():.2f} to {df['ESG_Score'].max():.2f}")
    
    # Analyze each component
    components = {
        'ESG_Score': 'Overall ESG',
        'Environmental': 'Environmental',
        'Social': 'Social',
        'Governance': 'Governance'
    }
    
    forecaster = RiskForecaster(model_type="arima")
    trend_analyzer = TrendAnalyzer()
    vol_analyzer = VolatilityAnalyzer()
    
    results = {}
    
    for col, label in components.items():
        print(f"\n2. {label} Component Analysis:")
        
        # Trend
        trend = trend_analyzer.analyze_trend(df[col])
        strength = trend_analyzer.calculate_trend_strength(df[col])
        print(f"   Trend: {trend} ({strength['trend_strength']})")
        
        # Volatility
        volatility = vol_analyzer.calculate_volatility(df[col])
        print(f"   Volatility: {volatility:.4f}")
        
        # Forecast
        result = forecaster.forecast(
            df, "Date", col, periods=90, frequency="D"
        )
        results[col] = result
        
        print(f"   30-day Forecast: {result.forecast_values[29]:.2f}")
        print(f"   90-day Forecast: {result.forecast_values[89]:.2f}")
    
    # Overall assessment
    print(f"\n3. Overall ESG Risk Assessment:")
    current_esg = df['ESG_Score'].iloc[-1]
    forecast_esg_30 = results['ESG_Score'].forecast_values[29]
    forecast_esg_90 = results['ESG_Score'].forecast_values[89]
    
    print(f"   Current ESG Score: {current_esg:.2f}")
    print(f"   30-day Forecast: {forecast_esg_30:.2f}")
    print(f"   90-day Forecast: {forecast_esg_90:.2f}")
    
    # Risk assessment
    if forecast_esg_90 < current_esg - 5:
        risk_level = "HIGH - ESG declining"
    elif forecast_esg_90 < current_esg:
        risk_level = "MEDIUM - Slight decline"
    else:
        risk_level = "LOW - ESG improving or stable"
    
    print(f"   Risk Level: {risk_level}")
    
    return results


if __name__ == "__main__":
    print("Complete Forecasting Workflow Examples")
    print("=" * 80)
    
    try:
        # Stock analysis
        stock_result = complete_stock_analysis()
        
        # ESG analysis
        esg_results = complete_esg_analysis()
        
        print("\n" + "=" * 80)
        print("Workflow completed successfully!")
        print("=" * 80)
        
    except ImportError as e:
        print(f"\nError: {e}")
        print("\nPlease install required packages:")
        print("  pip install prophet statsmodels scipy")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
