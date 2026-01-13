"""Risk forecasting using Prophet and ARIMA."""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    PROPHET_AVAILABLE = False

try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.stattools import adfuller
    ARIMA_AVAILABLE = True
except ImportError:
    ARIMA_AVAILABLE = False


@dataclass
class ForecastResult:
    """Forecast result with predictions and metrics."""
    forecast_dates: List[str]
    forecast_values: List[float]
    lower_bound: List[float]
    upper_bound: List[float]
    trend: str  # "increasing", "decreasing", "stable"
    volatility: float
    confidence: float
    model_used: str
    metrics: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2, default=str)


class RiskForecaster:
    """
    Risk forecasting using Prophet and ARIMA.
    
    Supports:
    - Trend forecasting
    - Volatility analysis
    - Seasonality detection
    - Confidence intervals
    """
    
    def __init__(self, model_type: str = "prophet"):
        """
        Initialize forecaster.
        
        Args:
            model_type: "prophet" or "arima"
        """
        self.model_type = model_type.lower()
        
        if self.model_type == "prophet" and not PROPHET_AVAILABLE:
            raise ImportError("Prophet not available. Install with: pip install prophet")
        if self.model_type == "arima" and not ARIMA_AVAILABLE:
            raise ImportError("statsmodels not available. Install with: pip install statsmodels")
    
    def forecast(
        self,
        data: pd.DataFrame,
        date_column: str,
        value_column: str,
        periods: int = 30,
        frequency: str = "D",
        include_volatility: bool = True,
        include_trend: bool = True
    ) -> ForecastResult:
        """
        Forecast time series data.
        
        Args:
            data: DataFrame with time series data
            date_column: Name of date column
            value_column: Name of value column
            periods: Number of periods to forecast
            frequency: Frequency ('D'=daily, 'W'=weekly, 'M'=monthly)
            include_volatility: Calculate volatility metrics
            include_trend: Analyze trend
            
        Returns:
            ForecastResult with predictions and analysis
        """
        # Prepare data
        df = self._prepare_data(data, date_column, value_column)
        
        if self.model_type == "prophet":
            forecast_result = self._forecast_prophet(df, periods, frequency)
        elif self.model_type == "arima":
            forecast_result = self._forecast_arima(df, periods, frequency)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        
        # Add volatility analysis
        if include_volatility:
            from app.core.forecasting.volatility import VolatilityAnalyzer
            vol_analyzer = VolatilityAnalyzer()
            volatility = vol_analyzer.calculate_volatility(df[value_column])
            forecast_result.volatility = volatility
        
        # Add trend analysis
        if include_trend:
            from app.core.forecasting.trend import TrendAnalyzer
            trend_analyzer = TrendAnalyzer()
            trend = trend_analyzer.analyze_trend(df[value_column])
            forecast_result.trend = trend
        
        return forecast_result
    
    def _prepare_data(
        self,
        data: pd.DataFrame,
        date_column: str,
        value_column: str
    ) -> pd.DataFrame:
        """Prepare data for forecasting."""
        df = data.copy()
        
        # Convert date column
        df[date_column] = pd.to_datetime(df[date_column])
        
        # Sort by date
        df = df.sort_values(date_column)
        
        # Remove duplicates
        df = df.drop_duplicates(subset=[date_column])
        
        # Ensure value column is numeric
        df[value_column] = pd.to_numeric(df[value_column], errors='coerce')
        
        # Remove NaN values
        df = df.dropna(subset=[date_column, value_column])
        
        return df
    
    def _forecast_prophet(
        self,
        df: pd.DataFrame,
        periods: int,
        frequency: str
    ) -> ForecastResult:
        """Forecast using Prophet."""
        if not PROPHET_AVAILABLE:
            raise ImportError("Prophet not available")
        
        # Prepare Prophet format (ds, y)
        prophet_df = pd.DataFrame({
            'ds': df.iloc[:, 0],  # Date column
            'y': df.iloc[:, 1]    # Value column
        })
        
        # Initialize and fit model
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            interval_width=0.95
        )
        
        model.fit(prophet_df)
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=periods, freq=frequency)
        
        # Forecast
        forecast = model.predict(future)
        
        # Extract forecast results
        forecast_dates = forecast['ds'].tail(periods).dt.strftime('%Y-%m-%d').tolist()
        forecast_values = forecast['yhat'].tail(periods).tolist()
        lower_bound = forecast['yhat_lower'].tail(periods).tolist()
        upper_bound = forecast['yhat_upper'].tail(periods).tolist()
        
        # Calculate confidence (based on interval width)
        confidence = 0.95
        
        # Calculate metrics
        metrics = self._calculate_metrics(
            prophet_df['y'].values,
            forecast['yhat'].head(len(prophet_df)).values
        )
        
        return ForecastResult(
            forecast_dates=forecast_dates,
            forecast_values=[float(v) for v in forecast_values],
            lower_bound=[float(v) for v in lower_bound],
            upper_bound=[float(v) for v in upper_bound],
            trend="stable",  # Will be updated by trend analyzer
            volatility=0.0,  # Will be updated by volatility analyzer
            confidence=confidence,
            model_used="prophet",
            metrics=metrics
        )
    
    def _forecast_arima(
        self,
        df: pd.DataFrame,
        periods: int,
        frequency: str
    ) -> ForecastResult:
        """Forecast using ARIMA."""
        if not ARIMA_AVAILABLE:
            raise ImportError("statsmodels not available")
        
        # Extract time series
        ts = df.iloc[:, 1].values  # Value column
        
        # Auto-select ARIMA parameters (simplified)
        order = self._auto_arima_order(ts)
        
        # Fit ARIMA model
        model = ARIMA(ts, order=order)
        fitted_model = model.fit()
        
        # Forecast
        forecast_result = fitted_model.forecast(steps=periods, alpha=0.05)
        forecast_values = forecast_result.tolist()
        
        # Get confidence intervals
        conf_int = fitted_model.get_forecast(steps=periods).conf_int()
        lower_bound = conf_int.iloc[:, 0].tolist()
        upper_bound = conf_int.iloc[:, 1].tolist()
        
        # Generate forecast dates
        last_date = df.iloc[-1, 0]  # Last date
        if frequency == 'D':
            delta = timedelta(days=1)
        elif frequency == 'W':
            delta = timedelta(weeks=1)
        elif frequency == 'M':
            delta = timedelta(days=30)
        else:
            delta = timedelta(days=1)
        
        forecast_dates = [
            (last_date + delta * (i + 1)).strftime('%Y-%m-%d')
            for i in range(periods)
        ]
        
        # Calculate metrics
        metrics = self._calculate_metrics(ts, fitted_model.fittedvalues)
        metrics['arima_order'] = order
        
        return ForecastResult(
            forecast_dates=forecast_dates,
            forecast_values=[float(v) for v in forecast_values],
            lower_bound=[float(v) for v in lower_bound],
            upper_bound=[float(v) for v in upper_bound],
            trend="stable",
            volatility=0.0,
            confidence=0.95,
            model_used="arima",
            metrics=metrics
        )
    
    def _auto_arima_order(self, ts: np.ndarray) -> Tuple[int, int, int]:
        """Auto-select ARIMA order (simplified)."""
        # Simplified auto-ARIMA (in production, use pmdarima)
        # Check stationarity
        try:
            adf_result = adfuller(ts)
            is_stationary = adf_result[1] < 0.05
        except:
            is_stationary = False
        
        # Simple order selection
        if is_stationary:
            # Try (1, 0, 1) for stationary data
            return (1, 0, 1)
        else:
            # Try (1, 1, 1) for non-stationary data
            return (1, 1, 1)
    
    def _calculate_metrics(
        self,
        actual: np.ndarray,
        predicted: np.ndarray
    ) -> Dict[str, float]:
        """Calculate forecast accuracy metrics."""
        # Align lengths
        min_len = min(len(actual), len(predicted))
        actual = actual[:min_len]
        predicted = predicted[:min_len]
        
        # Remove NaN
        mask = ~(np.isnan(actual) | np.isnan(predicted))
        actual = actual[mask]
        predicted = predicted[mask]
        
        if len(actual) == 0:
            return {}
        
        # Calculate metrics
        mae = np.mean(np.abs(actual - predicted))
        mse = np.mean((actual - predicted) ** 2)
        rmse = np.sqrt(mse)
        
        # Mean Absolute Percentage Error
        mape = np.mean(np.abs((actual - predicted) / (actual + 1e-10))) * 100
        
        # R-squared
        ss_res = np.sum((actual - predicted) ** 2)
        ss_tot = np.sum((actual - np.mean(actual)) ** 2)
        r_squared = 1 - (ss_res / (ss_tot + 1e-10))
        
        return {
            'mae': float(mae),
            'mse': float(mse),
            'rmse': float(rmse),
            'mape': float(mape),
            'r_squared': float(r_squared)
        }
