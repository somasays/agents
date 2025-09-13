"""
FRED API Tools for Economic Data
Following Agno Toolkit patterns for integration
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime, timedelta

from agno.tools import Toolkit
from fredapi import Fred

from config.settings import settings

logger = logging.getLogger(__name__)


class FREDTools(Toolkit):
    """Federal Reserve Economic Data (FRED) API tools"""
    
    def __init__(self):
        super().__init__(name="FRED Economic Data")
        
        # Initialize FRED API client
        if settings.FRED_API_KEY:
            self.fred = Fred(api_key=settings.FRED_API_KEY)
        else:
            logger.warning("FRED_API_KEY not set, FRED tools will not be available")
            self.fred = None
    
    def get_economic_indicators(
        self, 
        indicators: List[str], 
        limit: int = 1
    ) -> Dict[str, Any]:
        """
        Get current values for economic indicators
        
        Args:
            indicators: FRED series IDs (e.g., ['UNRATE', 'CPIAUCSL', 'DGS10'])
            limit: Number of most recent observations to fetch
            
        Returns:
            Dictionary with indicator values and metadata
        """
        if not self.fred:
            return {"error": "FRED API not available - check FRED_API_KEY"}
        
        results = {}
        
        for indicator in indicators:
            try:
                series = self.fred.get_series(indicator, limit=limit)
                if not series.empty:
                    current_value = float(series.iloc[-1])
                    latest_date = series.index[-1].strftime('%Y-%m-%d')
                    
                    # Calculate trend if we have multiple observations
                    trend = None
                    if limit > 1 and len(series) > 1:
                        previous_value = float(series.iloc[-2])
                        if previous_value != 0:
                            trend = ((current_value - previous_value) / previous_value * 100)
                    
                    results[indicator] = {
                        'value': current_value,
                        'date': latest_date,
                        'trend': trend,
                        'source': 'FRED'
                    }
                else:
                    results[indicator] = {
                        'error': 'No data available',
                        'source': 'FRED'
                    }
                    
            except Exception as e:
                logger.error(f"Error fetching FRED data for {indicator}: {e}")
                results[indicator] = {
                    'error': str(e),
                    'source': 'FRED'
                }
        
        return results
    
    def get_unemployment_rate(self) -> Dict[str, Any]:
        """Get current unemployment rate (UNRATE)"""
        return self.get_economic_indicators(['UNRATE'], limit=2)
    
    def get_inflation_rate(self) -> Dict[str, Any]:
        """Get current core CPI inflation (CPILFESL)"""
        return self.get_economic_indicators(['CPILFESL'], limit=2)
    
    def get_fed_funds_rate(self) -> Dict[str, Any]:
        """Get current federal funds rate (FEDFUNDS)"""
        return self.get_economic_indicators(['FEDFUNDS'], limit=2)
    
    def get_yield_curve_data(self) -> Dict[str, Any]:
        """Get key yield curve points"""
        yield_indicators = ['DGS3MO', 'DGS2', 'DGS5', 'DGS10', 'DGS30']
        return self.get_economic_indicators(yield_indicators, limit=1)
    
    def analyze_yield_curve(self) -> Dict[str, Any]:
        """
        Analyze yield curve shape and identify inversions
        
        Returns:
            Analysis of yield curve including inversion detection
        """
        yield_data = self.get_yield_curve_data()
        
        # Extract yield values, handling errors
        yields = {}
        for series_id, data in yield_data.items():
            if 'error' not in data and 'value' in data:
                maturity_map = {
                    'DGS3MO': '3M',
                    'DGS2': '2Y', 
                    'DGS5': '5Y',
                    'DGS10': '10Y',
                    'DGS30': '30Y'
                }
                maturity = maturity_map.get(series_id, series_id)
                yields[maturity] = data['value']
        
        # Analyze curve shape
        analysis = {
            'yields': yields,
            'inversions': [],
            'shape': 'insufficient_data',
            'timestamp': datetime.now().isoformat()
        }
        
        # Check for common inversions
        if '3M' in yields and '10Y' in yields:
            if yields['3M'] > yields['10Y']:
                analysis['inversions'].append('3M-10Y')
        
        if '2Y' in yields and '10Y' in yields:
            if yields['2Y'] > yields['10Y']:
                analysis['inversions'].append('2Y-10Y')
        
        # Determine overall curve shape
        if '2Y' in yields and '10Y' in yields:
            spread = yields['10Y'] - yields['2Y']
            if spread < -0.2:
                analysis['shape'] = 'inverted'
            elif spread < 0.2:
                analysis['shape'] = 'flat'
            elif spread > 2.0:
                analysis['shape'] = 'steep'
            else:
                analysis['shape'] = 'normal'
        
        analysis['inverted'] = len(analysis['inversions']) > 0
        
        return analysis