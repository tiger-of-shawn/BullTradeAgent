#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技术分析学习 - 演示版本（使用模拟数据）
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

def generate_sample_data(days=100):
    """生成模拟股票数据用于演示"""
    np.random.seed(42)
    dates = [datetime.now() - timedelta(days=i) for i in range(days)][::-1]
    
    # 生成随机价格数据
    price = 100.0
    prices = []
    volumes = []
    
    for _ in range(days):
        # 随机价格变动 (-2% to +2%)
        change = np.random.normal(0, 0.01)
        price = price * (1 + change)
        prices.append(price)
        volumes.append(np.random.randint(1000000, 5000000))
    
    df = pd.DataFrame({
        'Date': dates,
        'Open': prices,
        'High': [p * (1 + abs(np.random.normal(0, 0.005))) for p in prices],
        'Low': [p * (1 - abs(np.random.normal(0, 0.005))) for p in prices],
        'Close': prices,
        'Volume': volumes
    })
    df.set_index('Date', inplace=True)
    return df

def calculate_sma(data, window=20):
    """计算简单移动平均线"""
    return data['Close'].rolling(window=window).mean()

def calculate_ema(data, window=20):
    """计算指数移动平均线"""
    return data['Close'].ewm(span=window, adjust=False).mean()

def calculate_rsi(data, window=14):
    """计算相对强弱指数 (RSI)"""
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(data, fast=12, slow=26, signal=9):
    """计算MACD指标"""
    ema_fast = calculate_ema(data, fast)
    ema_slow = calculate_ema(data, slow)
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram

def calculate_bollinger_bands(data, window=20, num_std=2):
    """计算布林带"""
    sma = calculate_sma(data, window)
    std = data['Close'].rolling(window=window).std()
    upper_band = sma + (std * num_std)
    lower_band = sma - (std * num_std)
    return sma, upper_band, lower_band

def main():
    print("📈 技术分析学习 - 演示版本")
    print("=" * 50)
    
    # 生成模拟数据
    print("正在生成模拟股票数据...")
    stock_data = generate_sample_data(100)
    print(f"数据范围: {stock_data.index[0].strftime('%Y-%m-%d')} 到 {stock_data.index[-1].strftime('%Y-%m-%d')}")
    print(f"最新价格: ${stock_data['Close'].iloc[-1]:.2f}")
    print()
    
    # 计算各种技术指标
    print("📊 计算技术分析指标...")
    
    # 1. 移动平均线
    sma_20 = calculate_sma(stock_data, 20)
    ema_20 = calculate_ema(stock_data, 20)
    print(f"20日SMA: ${sma_20.iloc[-1]:.2f}")
    print(f"20日EMA: ${ema_20.iloc[-1]:.2f}")
    
    # 2. RSI
    rsi = calculate_rsi(stock_data)
    print(f"RSI (14日): {rsi.iloc[-1]:.2f}")
    
    # 3. MACD
    macd_line, signal_line, histogram = calculate_macd(stock_data)
    print(f"MACD: {macd_line.iloc[-1]:.4f}")
    print(f"Signal: {signal_line.iloc[-1]:.4f}")
    print(f"Histogram: {histogram.iloc[-1]:.4f}")
    
    # 4. 布林带
    sma_bb, upper_bb, lower_bb = calculate_bollinger_bands(stock_data)
    current_price = stock_data['Close'].iloc[-1]
    print(f"布林带 - 上轨: ${upper_bb.iloc[-1]:.2f}, 中轨: ${sma_bb.iloc[-1]:.2f}, 下轨: ${lower_bb.iloc[-1]:.2f}")
    
    # 简单的信号判断
    print("\n🔍 基础信号分析:")
    
    # RSI 信号
    if rsi.iloc[-1] > 70:
        print("⚠️  RSI > 70: 可能超买")
    elif rsi.iloc[-1] < 30:
        print("✅ RSI < 30: 可能超卖")
    else:
        print("📊 RSI 在正常范围 (30-70)")
    
    # 均线交叉信号
    if ema_20.iloc[-1] > sma_20.iloc[-1]:
        print("📈 EMA > SMA: 短期趋势向上")
    else:
        print("📉 EMA < SMA: 短期趋势向下")
    
    # 布林带位置
    if current_price > upper_bb.iloc[-1]:
        print("⚠️  价格在布林带上轨之上")
    elif current_price < lower_bb.iloc[-1]:
        print("✅ 价格在布林带下轨之下")
    else:
        print("📊 价格在布林带范围内")
    
    print("\n🎯 学习要点:")
    print("1. SMA (简单移动平均线): 平滑价格数据，识别趋势")
    print("2. EMA (指数移动平均线): 对近期价格赋予更高权重")
    print("3. RSI (相对强弱指数): 衡量超买/超卖状况 (0-100)")
    print("4. MACD: 趋势跟踪动量指标")
    print("5. 布林带: 衡量价格波动性和潜在突破点")
    
    return stock_data

if __name__ == "__main__":
    try:
        data = main()
        print("\n✅ 演示完成！当 yfinance API 冷却后，我们可以用真实数据测试。")
    except Exception as e:
        print(f"❌ 错误: {e}")