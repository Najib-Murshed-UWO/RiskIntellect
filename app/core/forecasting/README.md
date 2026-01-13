# Risk Forecasting Module

## Overview

The Risk Forecasting Module provides time series forecasting for risk metrics using Prophet and ARIMA, with volatility and trend analysis.

## Features

- **Prophet Forecasting**: Facebook Prophet for trend and seasonality
- **ARIMA Forecasting**: ARIMA models for time series
- **Volatility Analysis**: Standard deviation, GARCH, exponential weighted
- **Trend Analysis**: Linear regression, Mann-Kendall test
- **Risk Metrics**: VaR, CVaR calculations

## Quick Start

```python
from app.core.forecasting.forecaster import RiskForecaster
import pandas as pd

# Load time series data
df = pd.read_csv("stock_prices.csv")

# Create forecaster
forecaster = RiskForecaster(model_type="prophet")

# Forecast
result = forecaster.forecast(
    data=df,
    date_column="Date",
    value_column="Price",
    periods=30,
    frequency="D"
)

print(f"Trend: {result.trend}")
print(f"Volatility: {result.volatility}")
print(f"Forecast: {result.forecast_values}")
```

## Usage Examples

### Stock Price Forecasting

```python
from app.core.forecasting.forecaster import RiskForecaster
import pandas as pd

df = pd.read_csv("stock_prices.csv")

forecaster = RiskForecaster(model_type="prophet")
result = forecaster.forecast(
    df, "Date", "Price", periods=30, frequency="D"
)
```

### ESG Score Forecasting

```python
forecaster = RiskForecaster(model_type="arima")
result = forecaster.forecast(
    df, "Date", "ESG_Score", periods=90, frequency="D"
)
```

### Volatility Analysis

```python
from app.core.forecasting.volatility import VolatilityAnalyzer

vol_analyzer = VolatilityAnalyzer()
volatility = vol_analyzer.calculate_volatility(series)
regimes = vol_analyzer.identify_volatility_regimes(series)
var_95 = vol_analyzer.calculate_var(series, confidence_level=0.95)
```

### Trend Analysis

```python
from app.core.forecasting.trend import TrendAnalyzer

trend_analyzer = TrendAnalyzer()
trend = trend_analyzer.analyze_trend(series)
strength = trend_analyzer.calculate_trend_strength(series)
changes = trend_analyzer.detect_trend_changes(series)
```

## Model Selection

- **Prophet**: Best for data with strong seasonality and trends
- **ARIMA**: Best for stationary time series, more control over parameters

## Output Format

```json
{
  "forecast_dates": ["2024-02-01", "2024-02-02", ...],
  "forecast_values": [150.5, 151.2, ...],
  "lower_bound": [145.0, 146.0, ...],
  "upper_bound": [156.0, 157.0, ...],
  "trend": "increasing",
  "volatility": 0.025,
  "confidence": 0.95,
  "model_used": "prophet",
  "metrics": {
    "mae": 2.5,
    "rmse": 3.2,
    "r_squared": 0.85
  }
}
```

## Testing

Run test examples:
```bash
python examples/test_forecasting.py
```

Generate sample data:
```bash
python examples/generate_sample_time_series.py
```
