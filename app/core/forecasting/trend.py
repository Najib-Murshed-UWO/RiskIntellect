"""Trend analysis for risk metrics."""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from scipy import stats


class TrendAnalyzer:
    """Analyzes trends in time series risk metrics."""
    
    def analyze_trend(
        self,
        series: pd.Series,
        method: str = "linear"
    ) -> str:
        """
        Analyze trend direction.
        
        Args:
            series: Time series data
            method: "linear" (linear regression), "mann_kendall" (Mann-Kendall test)
            
        Returns:
            "increasing", "decreasing", or "stable"
        """
        if method == "linear":
            return self._linear_trend(series)
        elif method == "mann_kendall":
            return self._mann_kendall_trend(series)
        else:
            return self._linear_trend(series)
    
    def _linear_trend(self, series: pd.Series) -> str:
        """Determine trend using linear regression."""
        if len(series) < 2:
            return "stable"
        
        # Remove NaN
        series_clean = series.dropna()
        if len(series_clean) < 2:
            return "stable"
        
        # Create time index
        x = np.arange(len(series_clean))
        y = series_clean.values
        
        # Linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Determine trend based on slope and significance
        if p_value < 0.05:  # Statistically significant
            if slope > 0:
                return "increasing"
            elif slope < 0:
                return "decreasing"
        
        return "stable"
    
    def _mann_kendall_trend(self, series: pd.Series) -> str:
        """Determine trend using Mann-Kendall test (simplified)."""
        # Simplified Mann-Kendall (in production, use pymannkendall)
        series_clean = series.dropna()
        if len(series_clean) < 3:
            return "stable"
        
        # Calculate S statistic
        n = len(series_clean)
        s = 0
        for i in range(n - 1):
            for j in range(i + 1, n):
                s += np.sign(series_clean.iloc[j] - series_clean.iloc[i])
        
        # Determine trend
        if s > 0:
            return "increasing"
        elif s < 0:
            return "decreasing"
        else:
            return "stable"
    
    def calculate_trend_strength(
        self,
        series: pd.Series
    ) -> Dict[str, Any]:
        """
        Calculate trend strength and metrics.
        
        Args:
            series: Time series data
            
        Returns:
            Dictionary with trend metrics
        """
        series_clean = series.dropna()
        if len(series_clean) < 2:
            return {
                'slope': 0.0,
                'r_squared': 0.0,
                'p_value': 1.0,
                'trend_strength': 'none'
            }
        
        # Linear regression
        x = np.arange(len(series_clean))
        y = series_clean.values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Determine trend strength
        if abs(r_value) > 0.7:
            strength = 'strong'
        elif abs(r_value) > 0.4:
            strength = 'moderate'
        else:
            strength = 'weak'
        
        return {
            'slope': float(slope),
            'intercept': float(intercept),
            'r_squared': float(r_value ** 2),
            'p_value': float(p_value),
            'trend_strength': strength,
            'trend_direction': 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'stable'
        }
    
    def detect_trend_changes(
        self,
        series: pd.Series,
        window: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Detect trend change points.
        
        Args:
            series: Time series data
            window: Window size for trend calculation
            
        Returns:
            List of trend change points
        """
        changes = []
        series_clean = series.dropna()
        
        if len(series_clean) < window * 2:
            return changes
        
        # Calculate rolling trends
        for i in range(window, len(series_clean) - window):
            window1 = series_clean.iloc[i - window:i]
            window2 = series_clean.iloc[i:i + window]
            
            trend1 = self._linear_trend(window1)
            trend2 = self._linear_trend(window2)
            
            if trend1 != trend2:
                changes.append({
                    'index': i,
                    'date': series_clean.index[i] if hasattr(series_clean.index[i], 'strftime') else str(series_clean.index[i]),
                    'previous_trend': trend1,
                    'new_trend': trend2
                })
        
        return changes
