import os
import requests
import json

# 设置 API key
api_key = "BYOKB6COVHWW6UUT"

def get_stock_data(symbol):
    """使用 Alpha Vantage 获取股票数据"""
    # 获取日线数据
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={symbol}&apikey={api_key}"
    response = requests.get(url)
    data = response.json()
    
    if "Error Message" in data:
        print(f"Error: {data['Error Message']}")
        return None
    
    if "Time Series (Daily)" not in data:
        print(f"No daily data found for {symbol}")
        print(f"Available keys: {list(data.keys())}")
        return None
    
    time_series = data["Time Series (Daily)"]
    latest_date = max(time_series.keys())
    latest_data = time_series[latest_date]
    
    print(f"=== {symbol} 最新股价 ({latest_date}) ===")
    print(f"开盘价: ${latest_data['1. open']}")
    print(f"最高价: ${latest_data['2. high']}")
    print(f"最低价: ${latest_data['3. low']}")
    print(f"收盘价: ${latest_data['4. close']}")
    print(f"成交量: {latest_data['5. volume']}")
    
    # 获取公司概要信息
    overview_url = f"https://www.alphavantage.co/query?function=OVERVIEW&symbol={symbol}&apikey={api_key}"
    overview_response = requests.get(overview_url)
    overview_data = overview_response.json()
    
    if overview_data:
        print(f"\n=== {symbol} 公司概要 ===")
        print(f"公司名称: {overview_data.get('Name', 'N/A')}")
        print(f"市值: ${overview_data.get('MarketCapitalization', 'N/A')}")
        print(f"市盈率: {overview_data.get('PERatio', 'N/A')}")
        print(f"每股收益: ${overview_data.get('EPS', 'N/A')}")
        print(f"股息收益率: {overview_data.get('DividendYield', 'N/A')}")
    
    return data

if __name__ == "__main__":
    print("测试 Alpha Vantage API...")
    get_stock_data("BABA")