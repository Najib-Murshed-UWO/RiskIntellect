"""Volatility analysis for risk metrics."""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime


class VolatilityAnalyzer:
    """Analyzes volatility in time series risk metrics."""
    
    def calculate_volatility(
        self,
        series: pd.Series,
        method: str = "std"
    ) -> float:
        """
        Calculate volatility of a time series.
        
        Args:
            series: Time series data
            method: "std" (standard deviation), "garch" (GARCH), "ewm" (exponential weighted)
            
        Returns:
            Volatility measure
        """
        if method == "std":
            return float(series.std())
        elif method == "ewm":
            # Exponential weighted moving volatility
            returns = series.pct_change().dropna()
            ewm_vol = returns.ewm(span=30).std()
            return float(ewm_vol.iloc[-1] * np.sqrt(252))  # Annualized
        elif method == "garch":
            # Simplified GARCH (in production, use arch library)
            returns = series.pct_change().dropna()
            return float(returns.std() * np.sqrt(252))  # Annualized approximation
        else:
            return float(series.std())
    
    def calculate_rolling_volatility(
        self,
        series: pd.Series,
        window: int = 30
    ) -> pd.Series:
        """
        Calculate rolling volatility.
        
        Args:
            series: Time series data
            window: Rolling window size
            
        Returns:
            Series with rolling volatility
        """
        returns = series.pct_change().dropna()
        rolling_vol = returns.rolling(window=window).std() * np.sqrt(252)  # Annualized
        return rolling_vol
    
    def identify_volatility_regimes(
        self,
        series: pd.Series,
        window: int = 30
    ) -> Dict[str, Any]:
        """
        Identify high/low volatility regimes.
        
        Args:
            series: Time series data
            window: Rolling window size
            
        Returns:
            Dictionary with volatility regime information
        """
        rolling_vol = self.calculate_rolling_volatility(series, window)
        
        # Calculate thresholds
        vol_mean = rolling_vol.mean()
        vol_std = rolling_vol.std()
        
        high_threshold = vol_mean + vol_std
        low_threshold = vol_mean - vol_std
        
        # Identify regimes
        high_vol_periods = (rolling_vol > high_threshold).sum()
        low_vol_periods = (rolling_vol < low_threshold).sum()
        normal_vol_periods = len(rolling_vol) - high_vol_periods - low_vol_periods
        
        return {
            'current_volatility': float(rolling_vol.iloc[-1]) if len(rolling_vol) > 0 else 0.0,
            'average_volatility': float(vol_mean),
            'volatility_std': float(vol_std),
            'high_volatility_threshold': float(high_threshold),
            'low_volatility_threshold': float(low_threshold),
            'high_vol_periods': int(high_vol_periods),
            'low_vol_periods': int(low_vol_periods),
            'normal_vol_periods': int(normal_vol_periods),
            'current_regime': self._determine_regime(rolling_vol.iloc[-1] if len(rolling_vol) > 0 else 0.0,
                                                     high_threshold, low_threshold)
        }
    
    def _determine_regime(
        self,
        current_vol: float,
        high_threshold: float,
        low_threshold: float
    ) -> str:
        """Determine current volatility regime."""
        if current_vol > high_threshold:
            return "high"
        elif current_vol < low_threshold:
            return "low"
        else:
            return "normal"
    
    def calculate_var(
        self,
        series: pd.Series,
        confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Value at Risk (VaR).
        
        Args:
            series: Time series data
            confidence_level: Confidence level (e.g., 0.95 for 95%)
            
        Returns:
            VaR value
        """
        returns = series.pct_change().dropna()
        var = np.percentile(returns, (1 - confidence_level) * 100)
        return float(var)
    
    def calculate_cvar(
        self,
        series: pd.Series,
        confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Conditional Value at Risk (CVaR / Expected Shortfall).
        
        Args:
            series: Time series data
            confidence_level: Confidence level
            
        Returns:
            CVaR value
        """
        returns = series.pct_change().dropna()
        var = self.calculate_var(series, confidence_level)
        cvar = returns[returns <= var].mean()
        return float(cvar)
