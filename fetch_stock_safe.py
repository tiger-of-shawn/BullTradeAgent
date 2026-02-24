#!/usr/bin/env python3
"""
安全获取股票数据的脚本 - 带重试和缓存机制
"""
import yfinance as yf
import time
import json
import os
from datetime import datetime, timedelta

def fetch_stock_data(ticker, cache_file=None, max_retries=3):
    """
    安全获取股票数据，避免rate limit
    """
    # 检查缓存
    if cache_file and os.path.exists(cache_file):
        with open(cache_file, 'r') as f:
            cached = json.load(f)
        # 检查缓存是否过期（1小时）
        cache_time = datetime.fromisoformat(cached['timestamp'])
        if datetime.now() - cache_time < timedelta(hours=1):
            print("使用缓存数据...")
            return cached['data']
    
    for attempt in range(max_retries):
        try:
            print(f"尝试获取 {ticker} 数据... (尝试 {attempt + 1}/{max_retries})")
            stock = yf.Ticker(ticker)
            
            # 获取历史数据
            hist = stock.history(period='5d')
            if hist.empty:
                raise ValueError("历史数据为空")
            
            # 获取基本信息
            info = stock.info
            
            # 准备结果
            result = {
                'ticker': ticker,
                'latest_price': {
                    'date': str(hist.index[-1].strftime('%Y-%m-%d')),
                    'close': round(hist['Close'][-1], 2),
                    'open': round(hist['Open'][-1], 2),
                    'high': round(hist['High'][-1], 2),
                    'low': round(hist['Low'][-1], 2),
                    'volume': int(hist['Volume'][-1])
                },
                'key_metrics': {
                    'market_cap': info.get('marketCap', 0),
                    'pe_ratio': info.get('trailingPE', 'N/A'),
                    'eps': info.get('trailingEps', 'N/A'),
                    'dividend_yield': round(info.get('dividendYield', 0) * 100, 2) if info.get('dividendYield') else 'N/A',
                    '52w_high': info.get('fiftyTwoWeekHigh', 'N/A'),
                    '52w_low': info.get('fiftyTwoWeekLow', 'N/A')
                }
            }
            
            # 保存到缓存
            if cache_file:
                cache_data = {
                    'timestamp': datetime.now().isoformat(),
                    'data': result
                }
                with open(cache_file, 'w') as f:
                    json.dump(cache_data, f, indent=2, default=str)
            
            return result
            
        except Exception as e:
            print(f"错误: {e}")
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) * 30  # 指数退避：30s, 60s, 120s
                print(f"等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
            else:
                print("所有重试都失败了")
                return None

if __name__ == "__main__":
    # 等待60秒让rate limit冷却
    print("等待60秒让Yahoo Finance API冷却...")
    time.sleep(60)
    
    data = fetch_stock_data('BABA', 'baba_cache.json')
    if data:
        print("\n=== 最新股价 ===")
        print(f"日期: {data['latest_price']['date']}")
        print(f"收盘价: ${data['latest_price']['close']}")
        print(f"开盘价: ${data['latest_price']['open']}")
        print(f"最高价: ${data['latest_price']['high']}")
        print(f"最低价: ${data['latest_price']['low']}")
        print(f"成交量: {data['latest_price']['volume']}")
        
        print("\n=== 关键指标 ===")
        print(f"市值: ${data['key_metrics']['market_cap']}")
        print(f"市盈率 (TTM): {data['key_metrics']['pe_ratio']}")
        print(f"每股收益 (EPS): ${data['key_metrics']['eps']}")
        print(f"股息率: {data['key_metrics']['dividend_yield']}%")
        print(f"52周高点: ${data['key_metrics']['52w_high']}")
        print(f"52周低点: ${data['key_metrics']['52w_low']}")
    else:
        print("无法获取股票数据，请稍后再试")