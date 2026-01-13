"""API routes for forecasting operations."""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
import pandas as pd
from pydantic import BaseModel, Field

from app.core.forecasting.forecaster import RiskForecaster
from app.core.forecasting.volatility import VolatilityAnalyzer
from app.core.forecasting.trend import TrendAnalyzer


router = APIRouter()


class ForecastRequest(BaseModel):
    """Request model for forecasting."""
    data: List[Dict[str, Any]] = Field(..., description="Time series data as list of records")
    date_column: str = Field(..., description="Name of date column")
    value_column: str = Field(..., description="Name of value column")
    periods: int = Field(30, ge=1, le=365, description="Number of periods to forecast")
    frequency: str = Field("D", description="Frequency: D (daily), W (weekly), M (monthly)")
    model_type: str = Field("prophet", description="Model type: prophet or arima")
    include_volatility: bool = Field(True, description="Include volatility analysis")
    include_trend: bool = Field(True, description="Include trend analysis")


@router.post("/forecast/trend")
async def forecast_trend(request: ForecastRequest) -> Dict[str, Any]:
    """
    Forecast time series trend.
    
    Request body:
    {
        "data": [
            {"Date": "2024-01-01", "Price": 150.0},
            {"Date": "2024-01-02", "Price": 151.0},
            ...
        ],
        "date_column": "Date",
        "value_column": "Price",
        "periods": 30,
        "frequency": "D",
        "model_type": "prophet",
        "include_volatility": true,
        "include_trend": true
    }
    """
    try:
        # Convert to DataFrame
        df = pd.DataFrame(request.data)
        
        # Create forecaster
        forecaster = RiskForecaster(model_type=request.model_type)
        
        # Forecast
        result = forecaster.forecast(
            data=df,
            date_column=request.date_column,
            value_column=request.value_column,
            periods=request.periods,
            frequency=request.frequency,
            include_volatility=request.include_volatility,
            include_trend=request.include_trend
        )
        
        return result.to_dict()
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/volatility")
async def analyze_volatility(
    data: List[Dict[str, Any]],
    value_column: str,
    method: str = "std"
) -> Dict[str, Any]:
    """
    Analyze volatility of time series data.
    
    Request body:
    {
        "data": [...],
        "value_column": "Price",
        "method": "std"
    }
    """
    try:
        df = pd.DataFrame(data)
        
        vol_analyzer = VolatilityAnalyzer()
        
        # Calculate volatility
        volatility = vol_analyzer.calculate_volatility(
            df[value_column],
            method=method
        )
        
        # Identify regimes
        regimes = vol_analyzer.identify_volatility_regimes(df[value_column])
        
        # Calculate VaR
        var_95 = vol_analyzer.calculate_var(df[value_column], 0.95)
        cvar_95 = vol_analyzer.calculate_cvar(df[value_column], 0.95)
        
        return {
            "volatility": volatility,
            "regimes": regimes,
            "var_95": var_95,
            "cvar_95": cvar_95
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forecast/trend-analysis")
async def analyze_trend(
    data: List[Dict[str, Any]],
    value_column: str,
    method: str = "linear"
) -> Dict[str, Any]:
    """
    Analyze trend in time series data.
    
    Request body:
    {
        "data": [...],
        "value_column": "Price",
        "method": "linear"
    }
    """
    try:
        df = pd.DataFrame(data)
        
        trend_analyzer = TrendAnalyzer()
        
        # Analyze trend
        trend = trend_analyzer.analyze_trend(df[value_column], method=method)
        
        # Calculate trend strength
        strength = trend_analyzer.calculate_trend_strength(df[value_column])
        
        # Detect trend changes
        changes = trend_analyzer.detect_trend_changes(df[value_column])
        
        return {
            "trend": trend,
            "trend_strength": strength,
            "trend_changes": changes
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
