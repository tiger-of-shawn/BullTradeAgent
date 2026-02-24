#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技术分析学习框架
包含常用技术指标的实现和解释
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import Optional

class TechnicalIndicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_sma(data: pd.Series, window: int) -> pd.Series:
        """
        计算简单移动平均线 (Simple Moving Average)
        SMA = (P1 + P2 + ... + Pn) / n
        """
        return data.rolling(window=window).mean()
    
    @staticmethod
    def calculate_ema(data: pd.Series, window: int) -> pd.Series:
        """
        计算指数移动平均线 (Exponential Moving Average)
        EMA 更重视近期价格，对价格变化更敏感
        """
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def calculate_macd(data: pd.Series, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9):
        """
        计算 MACD 指标 (Moving Average Convergence Divergence)
        MACD Line = 12日EMA - 26日EMA
        Signal Line = MACD Line 的9日EMA
        Histogram = MACD Line - Signal Line
        """
        fast_ema = data.ewm(span=fast_period, adjust=False).mean()
        slow_ema = data.ewm(span=slow_period, adjust=False).mean()
        macd_line = fast_ema - slow_ema
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_rsi(data: pd.Series, window: int = 14) -> pd.Series:
        """
        计算 RSI (Relative Strength Index) 相对强弱指数
        RSI = 100 - (100 / (1 + RS))
        RS = 平均涨幅 / 平均跌幅
        范围：0-100，通常70以上超买，30以下超卖
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, window: int = 20, num_std: int = 2):
        """
        计算布林带 (Bollinger Bands)
        中轨：20日SMA
        上轨：中轨 + 2倍标准差
        下轨：中轨 - 2倍标准差
        """
        sma = data.rolling(window=window).mean()
        std = data.rolling(window=window).std()
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        return upper_band, sma, lower_band
    
    @staticmethod
    def calculate_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, 
                           k_window: int = 14, d_window: int = 3):
        """
        计算随机指标 (Stochastic Oscillator)
        %K = (当前收盘价 - 最近n日最低价) / (最近n日最高价 - 最近n日最低价) * 100
        %D = %K 的m日SMA
        """
        lowest_low = low.rolling(window=k_window).min()
        highest_high = high.rolling(window=k_window).max()
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_window).mean()
        return k_percent, d_percent

def demonstrate_technical_analysis():
    """演示技术分析指标的使用"""
    print("=== 技术分析学习指南 ===\n")
    
    # 由于 yfinance 被速率限制，我们先用模拟数据演示
    print("1. 简单移动平均线 (SMA)")
    print("   - 作用：平滑价格波动，识别趋势方向")
    print("   - 常用周期：5日、10日、20日、50日、200日")
    print("   - 金叉：短期SMA上穿长期SMA（买入信号）")
    print("   - 死叉：短期SMA下穿长期SMA（卖出信号）\n")
    
    print("2. 指数移动平均线 (EMA)")
    print("   - 作用：比SMA更重视近期价格，反应更快")
    print("   - 常用于短期交易策略\n")
    
    print("3. MACD 指标")
    print("   - 组成：MACD线、信号线、柱状图")
    print("   - 买入信号：MACD线上穿信号线")
    print("   - 卖出信号：MACD线下穿信号线")
    print("   - 柱状图变长：趋势加强\n")
    
    print("4. RSI (相对强弱指数)")
    print("   - 范围：0-100")
    print("   - >70：超买区域，可能回调")
    print("   - <30：超卖区域，可能反弹")
    print("   - 背离：价格创新高但RSI未创新高，可能反转\n")
    
    print("5. 布林带")
    print("   - 价格触及上轨：可能超买")
    print("   - 价格触及下轨：可能超卖")
    print("   - 带宽收窄：波动率降低，可能即将突破\n")
    
    print("6. 随机指标")
    print("   - %K线和%D线")
    print("   - >80：超买")
    print("   - <20：超卖")
    print("   - 交叉信号：类似MACD\n")

if __name__ == "__main__":
    demonstrate_technical_analysis()
    
    # 当 yfinance 可用时，取消下面的注释来获取真实数据
    """
    try:
        import yfinance as yf
        print("\n正在获取 BABA 股票数据...")
        stock = yf.Ticker('BABA')
        hist = stock.history(period='3mo')  # 获取3个月数据用于技术分析
        
        if not hist.empty:
            print(f"成功获取 {len(hist)} 天的数据")
            
            # 计算各种技术指标
            indicators = TechnicalIndicators()
            
            # SMA
            hist['SMA_20'] = indicators.calculate_sma(hist['Close'], 20)
            hist['SMA_50'] = indicators.calculate_sma(hist['Close'], 50)
            
            # EMA
            hist['EMA_12'] = indicators.calculate_ema(hist['Close'], 12)
            hist['EMA_26'] = indicators.calculate_ema(hist['Close'], 26)
            
            # MACD
            macd_line, signal_line, histogram = indicators.calculate_macd(hist['Close'])
            hist['MACD'] = macd_line
            hist['MACD_Signal'] = signal_line
            hist['MACD_Hist'] = histogram
            
            # RSI
            hist['RSI'] = indicators.calculate_rsi(hist['Close'])
            
            # 布林带
            upper, middle, lower = indicators.calculate_bollinger_bands(hist['Close'])
            hist['BB_Upper'] = upper
            hist['BB_Middle'] = middle
            hist['BB_Lower'] = lower
            
            # 随机指标
            k, d = indicators.calculate_stochastic(hist['High'], hist['Low'], hist['Close'])
            hist['Stoch_K'] = k
            hist['Stoch_D'] = d
            
            # 显示最新指标值
            latest = hist.iloc[-1]
            print(f"\n=== BABA 最新指标 ({latest.name.date()}) ===")
            print(f"收盘价: ${latest['Close']:.2f}")
            print(f"SMA 20: ${latest['SMA_20']:.2f}")
            print(f"SMA 50: ${latest['SMA_50']:.2f}")
            print(f"MACD: {latest['MACD']:.4f}")
            print(f"MACD Signal: {latest['MACD_Signal']:.4f}")
            print(f"RSI: {latest['RSI']:.2f}")
            print(f"布林带上轨: ${latest['BB_Upper']:.2f}")
            print(f"布林带下轨: ${latest['BB_Lower']:.2f}")
            print(f"随机K: {latest['Stoch_K']:.2f}")
            print(f"随机D: {latest['Stoch_D']:.2f}")
            
        else:
            print("未能获取股票数据")
            
    except Exception as e:
        print(f"获取数据时出错: {e}")
    """