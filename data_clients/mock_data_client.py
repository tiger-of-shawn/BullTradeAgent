#!/usr/bin/env python3
"""
Mock Data Client for TradingAgents
Provides realistic simulated stock data for development and testing
"""
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd


class MockDataClient:
    """Mock data client that generates realistic stock market data"""
    
    def __init__(self):
        self.stocks = {
            'BABA': {
                'name': 'Alibaba Group',
                'sector': 'Technology',
                'base_price': 85.50,
                'volatility': 0.03,
                'market_cap': 210000000000,
                'pe_ratio': 12.5,
                'eps': 6.84,
                'dividend_yield': 0.012,
                '52w_high': 120.00,
                '52w_low': 70.00
            },
            'AAPL': {
                'name': 'Apple Inc.',
                'sector': 'Technology',
                'base_price': 175.00,
                'volatility': 0.02,
                'market_cap': 2800000000000,
                'pe_ratio': 28.0,
                'eps': 6.25,
                'dividend_yield': 0.005,
                '52w_high': 198.00,
                '52w_low': 145.00
            },
            'TSLA': {
                'name': 'Tesla Inc.',
                'sector': 'Automotive',
                'base_price': 250.00,
                'volatility': 0.05,
                'market_cap': 800000000000,
                'pe_ratio': 65.0,
                'eps': 3.85,
                'dividend_yield': 0.0,
                '52w_high': 290.00,
                '52w_low': 180.00
            }
        }
    
    def get_stock_info(self, symbol: str) -> Dict:
        """Get company information for a stock symbol"""
        if symbol not in self.stocks:
            raise ValueError(f"Stock symbol {symbol} not found in mock data")
        
        stock = self.stocks[symbol]
        return {
            'symbol': symbol,
            'longName': stock['name'],
            'sector': stock['sector'],
            'marketCap': stock['market_cap'],
            'trailingPE': stock['pe_ratio'],
            'trailingEps': stock['eps'],
            'dividendYield': stock['dividend_yield'],
            'fiftyTwoWeekHigh': stock['52w_high'],
            'fiftyTwoWeekLow': stock['52w_low']
        }
    
    def get_historical_data(self, symbol: str, period: str = '5d') -> pd.DataFrame:
        """Generate historical price data"""
        if symbol not in self.stocks:
            raise ValueError(f"Stock symbol {symbol} not found in mock data")
        
        stock = self.stocks[symbol]
        base_price = stock['base_price']
        volatility = stock['volatility']
        
        # Determine number of days based on period
        period_days = {
            '1d': 1,
            '5d': 5,
            '1mo': 21,
            '3mo': 63,
            '6mo': 126,
            '1y': 252
        }.get(period, 5)
        
        # Generate dates (business days only)
        dates = []
        current_date = datetime.now()
        days_added = 0
        
        while len(dates) < period_days:
            if current_date.weekday() < 5:  # Monday to Friday
                dates.append(current_date.strftime('%Y-%m-%d'))
            current_date -= timedelta(days=1)
        
        dates.reverse()
        
        # Generate price data with realistic patterns
        prices = []
        current_price = base_price
        
        for i in range(period_days):
            # Add some randomness with trend
            change_pct = random.gauss(0, volatility)
            current_price *= (1 + change_pct)
            
            # Ensure price stays within reasonable bounds
            min_price = stock['52w_low'] * 0.9
            max_price = stock['52w_high'] * 1.1
            current_price = max(min_price, min(max_price, current_price))
            
            # Generate OHLC data
            open_price = current_price * random.uniform(0.995, 1.005)
            high_price = open_price * random.uniform(1.005, 1.02)
            low_price = open_price * random.uniform(0.98, 0.995)
            close_price = random.uniform(low_price, high_price)
            volume = random.randint(1000000, 10000000)
            
            prices.append({
                'Date': dates[i],
                'Open': round(open_price, 2),
                'High': round(high_price, 2),
                'Low': round(low_price, 2),
                'Close': round(close_price, 2),
                'Volume': volume
            })
        
        df = pd.DataFrame(prices)
        df.set_index('Date', inplace=True)
        return df
    
    def get_real_time_price(self, symbol: str) -> float:
        """Get current simulated price"""
        if symbol not in self.stocks:
            raise ValueError(f"Stock symbol {symbol} not found in mock data")
        
        stock = self.stocks[symbol]
        base_price = stock['base_price']
        volatility = stock['volatility']
        
        # Add small random fluctuation
        current_price = base_price * (1 + random.gauss(0, volatility * 0.5))
        return round(current_price, 2)


# Global instance for easy access
mock_data_client = MockDataClient()


if __name__ == "__main__":
    # Test the mock data client
    client = MockDataClient()
    
    print("=== Mock BABA Stock Info ===")
    info = client.get_stock_info('BABA')
    print(json.dumps(info, indent=2))
    
    print("\n=== Mock BABA Historical Data (5d) ===")
    hist = client.get_historical_data('BABA', '5d')
    print(hist)
    
    print(f"\n=== Current Mock Price: ${client.get_real_time_price('BABA')}")