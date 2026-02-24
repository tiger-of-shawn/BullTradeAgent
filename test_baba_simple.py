#!/usr/bin/env python3
import yfinance as yf
import time
import sys

def get_baba_data():
    print("尝试获取 BABA 基本信息...")
    try:
        stock = yf.Ticker('BABA')
        # 先尝试获取基本信息
        info = stock.info
        if info and 'regularMarketPrice' in info:
            print(f"当前价格: ${info['regularMarketPrice']}")
            print(f"公司名称: {info.get('longName', 'N/A')}")
            print(f"市值: ${info.get('marketCap', 'N/A')}")
        else:
            print("基本信息获取成功，但缺少关键字段")
            print(f"可用字段数量: {len(info) if info else 0}")
        
        # 等待几秒后再尝试历史数据
        time.sleep(5)
        print("\n尝试获取最近的历史数据...")
        hist = stock.history(period='1d')
        if not hist.empty:
            latest = hist.iloc[-1]
            print(f"最新收盘价: ${latest['Close']:.2f}")
            print(f"成交量: {latest['Volume']:,}")
        else:
            print("历史数据为空")
            
    except Exception as e:
        print(f"错误: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = get_baba_data()
    if not success:
        sys.exit(1)