"""
Alpha Vantage Data Client for TradingAgents
Provides stock price and financial data with better rate limits than yfinance.
"""
import os
import requests
import pandas as pd
from typing import Dict, Any, Optional
from datetime import datetime

class AlphaVantageClient:
    def __init__(self, api_key: str = None):
        """
        Initialize Alpha Vantage client.
        
        Args:
            api_key: Alpha Vantage API key. If not provided, tries to get from ALPHA_VANTAGE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv('ALPHA_VANTAGE_API_KEY')
        if not self.api_key:
            raise ValueError("Alpha Vantage API key is required. Set ALPHA_VANTAGE_API_KEY environment variable.")
        
        self.base_url = "https://www.alphavantage.co/query"
    
    def get_daily_data(self, symbol: str, outputsize: str = "compact") -> pd.DataFrame:
        """
        Get daily stock data for a symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'BABA')
            outputsize: 'compact' (last 100 days) or 'full' (20+ years)
            
        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume
        """
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'outputsize': outputsize,
            'apikey': self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        data = response.json()
        
        if 'Error Message' in data:
            raise ValueError(f"Alpha Vantage Error: {data['Error Message']}")
        
        if 'Note' in data:
            raise ValueError(f"Alpha Vantage Rate Limit: {data['Note']}")
        
        # Extract time series data
        time_series = data.get('Time Series (Daily)', {})
        if not time_series:
            raise ValueError(f"No data found for symbol: {symbol}")
        
        # Convert to DataFrame
        df = pd.DataFrame.from_dict(time_series, orient='index')
        df.index = pd.to_datetime(df.index)
        df = df.rename(columns={
            '1. open': 'Open',
            '2. high': 'High', 
            '3. low': 'Low',
            '4. close': 'Close',
            '5. volume': 'Volume'
        })
        df = df.astype(float)
        df = df.sort_index()  # Sort by date ascending
        
        return df
    
    def get_company_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get company overview information.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with company information
        """
        params = {
            'function': 'OVERVIEW',
            'symbol': symbol,
            'apikey': self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        data = response.json()
        
        if 'Error Message' in data:
            raise ValueError(f"Alpha Vantage Error: {data['Error Message']}")
            
        return data
    
    def get_intraday_data(self, symbol: str, interval: str = "5min") -> pd.DataFrame:
        """
        Get intraday stock data.
        
        Args:
            symbol: Stock symbol
            interval: Time interval ('1min', '5min', '15min', '30min', '60min')
            
        Returns:
            DataFrame with intraday data
        """
        params = {
            'function': 'TIME_SERIES_INTRADAY',
            'symbol': symbol,
            'interval': interval,
            'apikey': self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        data = response.json()
        
        if 'Error Message' in data:
            raise ValueError(f"Alpha Vantage Error: {data['Error Message']}")
        
        if 'Note' in data:
            raise ValueError(f"Alpha Vantage Rate Limit: {data['Note']}")
        
        key = f'Time Series ({interval})'
        time_series = data.get(key, {})
        if not time_series:
            raise ValueError(f"No intraday data found for symbol: {symbol}")
        
        df = pd.DataFrame.from_dict(time_series, orient='index')
        df.index = pd.to_datetime(df.index)
        df = df.rename(columns={
            '1. open': 'Open',
            '2. high': 'High',
            '3. low': 'Low',
            '4. close': 'Close',
            '5. volume': 'Volume'
        })
        df = df.astype(float)
        df = df.sort_index()
        
        return df

# Example usage and testing
if __name__ == "__main__":
    # Test the client
    try:
        client = AlphaVantageClient()
        print("✅ Alpha Vantage Client initialized successfully!")
        
        # Get daily data
        df = client.get_daily_data("BABA")
        print(f"📊 Retrieved {len(df)} days of BABA data")
        print(f"Latest close: ${df['Close'].iloc[-1]:.2f}")
        
        # Get company info
        info = client.get_company_info("BABA")
        print(f"🏢 Company: {info.get('Name', 'N/A')}")
        print(f"📈 Market Cap: ${info.get('MarketCapitalization', 'N/A')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")