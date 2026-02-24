#!/usr/bin/env python3
"""
Test script to fetch BABA stock data using Alpha Vantage API
"""
import os
import requests
import json
from datetime import datetime

# Load API key from .env file
def load_env():
    env_vars = {}
    try:
        with open('.env', 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value.strip('"').strip("'")
    except FileNotFoundError:
        print("Warning: .env file not found")
    return env_vars

def fetch_stock_data(symbol, api_key):
    """Fetch stock data from Alpha Vantage"""
    # Daily data endpoint
    url = f"https://www.alphavantage.co/query"
    
    # Get daily time series
    params = {
        'function': 'TIME_SERIES_DAILY',
        'symbol': symbol,
        'apikey': api_key,
        'outputsize': 'compact'  # Last 100 days
    }
    
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"HTTP {response.status_code}: {response.text}")
    
    data = response.json()
    
    if "Error Message" in data:
        raise Exception(f"Alpha Vantage Error: {data['Error Message']}")
    
    if "Note" in data:
        print(f"Warning: {data['Note']}")
    
    return data

def fetch_company_overview(symbol, api_key):
    """Fetch company overview from Alpha Vantage"""
    url = f"https://www.alphavantage.co/query"
    params = {
        'function': 'OVERVIEW',
        'symbol': symbol,
        'apikey': api_key
    }
    
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"HTTP {response.status_code}: {response.text}")
    
    data = response.json()
    
    if "Error Message" in data:
        raise Exception(f"Alpha Vantage Error: {data['Error Message']}")
    
    return data

def main():
    # Load environment variables
    env = load_env()
    api_key = env.get('ALPHA_VANTAGE_API_KEY')
    
    if not api_key:
        print("Error: ALPHA_VANTAGE_API_KEY not found in .env file")
        return
    
    symbol = 'BABA'
    
    try:
        print(f"Fetching {symbol} data from Alpha Vantage...")
        
        # Get stock price data
        price_data = fetch_stock_data(symbol, api_key)
        
        # Get company overview
        overview_data = fetch_company_overview(symbol, api_key)
        
        # Extract latest price data
        if 'Time Series (Daily)' in price_data:
            time_series = price_data['Time Series (Daily)']
            latest_date = max(time_series.keys())
            latest_data = time_series[latest_date]
            
            print('\n=== 最新股价 ===')
            print(f'日期: {latest_date}')
            print(f'收盘价: ${float(latest_data["4. close"]):.2f}')
            print(f'开盘价: ${float(latest_data["1. open"]):.2f}')
            print(f'最高价: ${float(latest_data["2. high"]):.2f}')
            print(f'最低价: ${float(latest_data["3. low"]):.2f}')
            print(f'成交量: {int(float(latest_data["5. volume"])):,}')
        else:
            print("Warning: No time series data found")
        
        # Extract company overview data
        if overview_data:
            print('\n=== 关键指标 ===')
            market_cap = overview_data.get('MarketCapitalization', 'N/A')
            if market_cap != 'N/A':
                market_cap = f"${int(market_cap):,}"
            print(f'市值: {market_cap}')
            
            pe_ratio = overview_data.get('PERatio', 'N/A')
            print(f'市盈率 (TTM): {pe_ratio}')
            
            eps = overview_data.get('EPS', 'N/A')
            if eps != 'N/A':
                eps = f"${float(eps):.2f}"
            print(f'每股收益 (EPS): {eps}')
            
            dividend_yield = overview_data.get('DividendYield', 'N/A')
            if dividend_yield != 'N/A' and dividend_yield != 'None':
                dividend_yield_pct = float(dividend_yield) * 100
                print(f'股息率: {dividend_yield_pct:.2f}%')
            else:
                print('股息率: N/A')
            
            week_high = overview_data.get('52WeekHigh', 'N/A')
            week_low = overview_data.get('52WeekLow', 'N/A')
            print(f'52周高点: ${week_high}')
            print(f'52周低点: ${week_low}')
        
        print(f"\n✅ 成功获取 {symbol} 数据！")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()