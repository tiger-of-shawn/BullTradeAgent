#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MACD (Moving Average Convergence Divergence) 深度学习
==================================================

MACD 是最流行的技术分析指标之一，由 Gerald Appel 在 1970 年代开发。
它结合了趋势跟踪和动量指标的特点。

组成部分：
1. MACD 线 = 12日EMA - 26日EMA
2. Signal 线 = MACD线的9日EMA  
3. Histogram = MACD线 - Signal线

交易信号：
- MACD线上穿Signal线：买入信号（金叉）
- MACD线下穿Signal线：卖出信号（死叉）
- Histogram从负转正：动量转强
- Histogram从正转负：动量转弱
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta


def calculate_ema(prices, period):
    """计算指数移动平均线 (EMA)"""
    return prices.ewm(span=period, adjust=False).mean()


def calculate_macd(prices, fast_period=12, slow_period=26, signal_period=9):
    """
    计算MACD指标
    
    参数:
    - prices: 价格序列 (通常是收盘价)
    - fast_period: 快速EMA周期 (默认12)
    - slow_period: 慢速EMA周期 (默认26) 
    - signal_period: Signal线周期 (默认9)
    
    返回:
    - macd_line: MACD线
    - signal_line: Signal线
    - histogram: Histogram
    """
    # 计算快速和慢速EMA
    fast_ema = calculate_ema(prices, fast_period)
    slow_ema = calculate_ema(prices, slow_period)
    
    # MACD线 = 快速EMA - 慢速EMA
    macd_line = fast_ema - slow_ema
    
    # Signal线 = MACD线的EMA
    signal_line = calculate_ema(macd_line, signal_period)
    
    # Histogram = MACD线 - Signal线
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram


def generate_signals(macd_line, signal_line, histogram):
    """生成交易信号"""
    signals = []
    
    # 找到交叉点
    for i in range(1, len(macd_line)):
        # 金叉 (买入信号)
        if macd_line.iloc[i-1] <= signal_line.iloc[i-1] and macd_line.iloc[i] > signal_line.iloc[i]:
            signals.append(('BUY', i, '金叉 - MACD上穿Signal'))
        
        # 死叉 (卖出信号)  
        elif macd_line.iloc[i-1] >= signal_line.iloc[i-1] and macd_line.iloc[i] < signal_line.iloc[i]:
            signals.append(('SELL', i, '死叉 - MACD下穿Signal'))
    
    # Histogram信号
    for i in range(1, len(histogram)):
        # Histogram从负转正
        if histogram.iloc[i-1] <= 0 and histogram.iloc[i] > 0:
            signals.append(('MOMENTUM_UP', i, '动量转强 - Histogram转正'))
        
        # Histogram从正转负
        elif histogram.iloc[i-1] >= 0 and histogram.iloc[i] < 0:
            signals.append(('MOMENTUM_DOWN', i, '动量转弱 - Histogram转负'))
    
    return signals


def create_sample_data():
    """生成模拟股票数据用于演示"""
    np.random.seed(42)
    dates = pd.date_range(start='2025-11-17', end='2026-02-24', freq='D')
    
    # 创建有趋势的价格数据
    base_price = 100
    trend = np.linspace(0, 10, len(dates))  # 缓慢上涨趋势
    noise = np.random.normal(0, 2, len(dates))  # 随机波动
    prices = base_price + trend + noise
    
    # 确保价格为正
    prices = np.maximum(prices, 50)
    
    df = pd.DataFrame({
        'Date': dates,
        'Close': prices
    })
    df.set_index('Date', inplace=True)
    return df


def plot_macd_analysis(df, macd_line, signal_line, histogram):
    """绘制MACD分析图"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # 价格图
    ax1.plot(df.index, df['Close'], 'b-', linewidth=1.5, label='收盘价')
    ax1.set_ylabel('价格 ($)')
    ax1.set_title('MACD 技术分析 - 价格图表')
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # MACD图
    ax2.plot(df.index, macd_line, 'b-', linewidth=1.5, label='MACD线')
    ax2.plot(df.index, signal_line, 'r--', linewidth=1.5, label='Signal线')
    ax2.bar(df.index, histogram, color=['red' if x < 0 else 'green' for x in histogram], 
            alpha=0.6, label='Histogram')
    ax2.set_ylabel('MACD值')
    ax2.set_title('MACD 指标')
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    plt.show()


def main():
    print("🎯 MACD (移动平均收敛/发散) 深度学习")
    print("=" * 50)
    
    # 生成模拟数据
    print("📊 生成模拟股票数据...")
    df = create_sample_data()
    print(f"数据范围: {df.index[0].strftime('%Y-%m-%d')} 到 {df.index[-1].strftime('%Y-%m-%d')}")
    print(f"最新价格: ${df['Close'].iloc[-1]:.2f}")
    print()
    
    # 计算MACD
    print("📈 计算MACD指标...")
    macd_line, signal_line, histogram = calculate_macd(df['Close'])
    
    # 显示最新值
    print(f"最新MACD值:")
    print(f"  MACD线: {macd_line.iloc[-1]:.4f}")
    print(f"  Signal线: {signal_line.iloc[-1]:.4f}") 
    print(f"  Histogram: {histogram.iloc[-1]:.4f}")
    print()
    
    # 生成信号
    print("🔍 生成交易信号...")
    signals = generate_signals(macd_line, signal_line, histogram)
    
    # 显示最近的信号
    recent_signals = [s for s in signals if s[1] > len(df) - 30]  # 最近30天的信号
    if recent_signals:
        print("最近的交易信号:")
        for signal_type, idx, description in recent_signals[-5:]:  # 显示最近5个
            date = df.index[idx].strftime('%Y-%m-%d')
            print(f"  {date}: {description}")
    else:
        print("  最近30天内无明显信号")
    print()
    
    # 解释MACD
    print("📚 MACD 学习要点:")
    print("1. 趋势确认: MACD线在零轴上方表示上涨趋势，下方表示下跌趋势")
    print("2. 交叉信号: 金叉(买入)和死叉(卖出)是最基本的交易信号")
    print("3. Histogram: 反映MACD线和Signal线的差距，显示动量强度")
    print("4. 背离现象: 价格创新高但MACD未创新高，可能预示趋势反转")
    print("5. 参数调整: 默认(12,26,9)适用于日线，短线可使用(5,13,5)")
    print()
    
    # 询问是否绘制图表
    try:
        plot_choice = input("是否要绘制MACD图表? (y/n): ").lower().strip()
        if plot_choice == 'y':
            plot_macd_analysis(df, macd_line, signal_line, histogram)
            print("\n✅ 图表已显示！")
        else:
            print("\n⏭️ 跳过图表绘制")
    except:
        print("\n⏭️ 在非交互环境中跳过图表绘制")
    
    print("\n🎯 MACD学习完成！")
    print("💡 提示: 实际交易中应结合其他指标和风险管理策略")


if __name__ == "__main__":
    main()