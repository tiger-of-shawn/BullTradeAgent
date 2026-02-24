#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSI (相对强弱指数) 深度学习
==========================

RSI 是最常用的技术分析指标之一，用于衡量价格变动的速度和变化，
帮助识别超买和超卖状况。

计算公式:
RSI = 100 - (100 / (1 + RS))
其中 RS = 平均上涨幅度 / 平均下跌幅度

标准参数: 14日周期
- RSI > 70: 超买区域 (可能回调)
- RSI < 30: 超卖区域 (可能反弹)
- RSI 在 40-60: 中性区域

高级用法:
1. 背离分析
2. 支撑阻力位
3. 多时间框架确认
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys

def generate_stock_data(days=100, seed=42):
    """生成模拟股票数据"""
    np.random.seed(seed)
    start_date = datetime(2025, 11, 17)
    dates = [start_date + timedelta(days=i) for i in range(days)]
    
    # 生成随机但合理的股价数据
    prices = [100.0]
    for i in range(1, days):
        # 添加一些趋势和波动
        change = np.random.normal(0, 1.5) + 0.1  # 微弱上涨趋势
        new_price = max(1.0, prices[-1] + change)
        prices.append(new_price)
    
    # 创建OHLC数据
    data = []
    for i, date in enumerate(dates):
        close = prices[i]
        # 随机生成开盘、最高、最低价
        if i == 0:
            open_price = close
        else:
            open_price = prices[i-1]
        
        high = max(close, open_price) + np.random.uniform(0, 2)
        low = min(close, open_price) - np.random.uniform(0, 2)
        low = max(1.0, low)
        
        volume = np.random.randint(1000000, 5000000)
        data.append({
            'Date': date,
            'Open': open_price,
            'High': high,
            'Low': low,
            'Close': close,
            'Volume': volume
        })
    
    df = pd.DataFrame(data)
    df.set_index('Date', inplace=True)
    return df

def calculate_rsi(prices, window=14):
    """计算RSI指标"""
    # 计算价格变化
    delta = prices.diff()
    
    # 分离上涨和下跌
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    
    # 计算RS和RSI
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def detect_rsi_signals(rsi_series, price_series):
    """检测RSI交易信号"""
    signals = []
    
    # 转换为DataFrame便于处理
    df = pd.DataFrame({'rsi': rsi_series, 'price': price_series})
    df = df.dropna()
    
    for i in range(1, len(df)):
        current_rsi = df['rsi'].iloc[i]
        prev_rsi = df['rsi'].iloc[i-1]
        current_price = df['price'].iloc[i]
        date = df.index[i]
        
        # 超买信号 (>70)
        if prev_rsi <= 70 and current_rsi > 70:
            signals.append({
                'date': date,
                'signal': '超买警告',
                'rsi': current_rsi,
                'price': current_price,
                'type': 'warning'
            })
        
        # 超卖信号 (<30)
        elif prev_rsi >= 30 and current_rsi < 30:
            signals.append({
                'date': date,
                'signal': '超卖机会',
                'rsi': current_rsi,
                'price': current_price,
                'type': 'opportunity'
            })
        
        # 从超买区域回落
        elif prev_rsi > 70 and current_rsi <= 70:
            signals.append({
                'date': date,
                'signal': '超买缓解',
                'rsi': current_rsi,
                'price': current_price,
                'type': 'recovery'
            })
        
        # 从超卖区域反弹
        elif prev_rsi < 30 and current_rsi >= 30:
            signals.append({
                'date': date,
                'signal': '超卖反弹',
                'rsi': current_rsi,
                'price': current_price,
                'type': 'bounce'
            })
    
    return signals

def analyze_divergence(prices, rsi_values):
    """简单背离分析"""
    # 这里简化实现，实际中需要更复杂的峰值检测
    recent_prices = prices.tail(20)
    recent_rsi = rsi_values.tail(20)
    
    price_high = recent_prices.max()
    price_low = recent_prices.min()
    rsi_high = recent_rsi.max()
    rsi_low = recent_rsi.min()
    
    divergence_info = []
    
    # 检查是否可能出现顶背离（价格新高但RSI未新高）
    if (prices.iloc[-1] > prices.iloc[-10:-1].max() and 
        rsi_values.iloc[-1] < rsi_values.iloc[-10:-1].max()):
        divergence_info.append("⚠️ 可能出现顶背离：价格创新高但RSI未创新高")
    
    # 检查是否可能出现底背离（价格新低但RSI未新低）
    if (prices.iloc[-1] < prices.iloc[-10:-1].min() and 
        rsi_values.iloc[-1] > rsi_values.iloc[-10:-1].min()):
        divergence_info.append("✅ 可能出现底背离：价格创新低但RSI未创新低")
    
    return divergence_info

def main():
    print("🎯 RSI (相对强弱指数) 深度学习")
    print("=" * 50)
    
    # 生成模拟数据
    print("📊 生成模拟股票数据...")
    df = generate_stock_data(days=100, seed=123)
    print(f"数据范围: {df.index[0].strftime('%Y-%m-%d')} 到 {df.index[-1].strftime('%Y-%m-%d')}")
    print(f"最新价格: ${df['Close'].iloc[-1]:.2f}")
    
    # 计算RSI
    print("\n📈 计算RSI指标...")
    rsi = calculate_rsi(df['Close'], window=14)
    latest_rsi = rsi.iloc[-1]
    print(f"最新RSI (14日): {latest_rsi:.2f}")
    
    # 分析当前状态
    if latest_rsi > 70:
        status = "🔴 超买区域"
    elif latest_rsi < 30:
        status = "🟢 超卖区域"
    else:
        status = "🟡 中性区域"
    print(f"当前状态: {status}")
    
    # 检测信号
    print("\n🔍 检测RSI交易信号...")
    signals = detect_rsi_signals(rsi, df['Close'])
    
    # 显示最近的信号
    recent_signals = [s for s in signals if s['date'] >= df.index[-10]]
    if recent_signals:
        print("最近的RSI信号:")
        for signal in recent_signals[-5:]:  # 最多显示5个
            print(f"  {signal['date'].strftime('%Y-%m-%d')}: {signal['signal']} "
                  f"(RSI: {signal['rsi']:.2f}, 价格: ${signal['price']:.2f})")
    else:
        print("  近期无显著RSI信号")
    
    # 背离分析
    print("\n🔄 背离分析...")
    divergences = analyze_divergence(df['Close'], rsi)
    if divergences:
        for div in divergences:
            print(f"  {div}")
    else:
        print("  未检测到明显背离信号")
    
    # 学习要点
    print("\n📚 RSI 学习要点:")
    print("1. 超买/超卖: RSI>70超买，<30超卖，但强势股可长期维持在超买区")
    print("2. 背离信号: 价格与RSI走势不一致时，可能预示趋势反转")
    print("3. 中心线: RSI=50是多空分界线，上穿50偏多，下穿50偏空")
    print("4. 参数调整: 短线交易可用9日RSI，长线用21日RSI")
    print("5. 组合使用: RSI应与其他指标(如MACD、均线)结合使用")
    
    print("\n🎯 RSI学习完成！")
    print("💡 提示: 实际交易中RSI信号需要结合价格形态和成交量确认")

if __name__ == "__main__":
    main()