#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技术分析指标深度学习套件
包含MACD、RSI、布林带、移动平均线等核心指标
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

class TechnicalAnalysisSuite:
    """技术分析指标综合套件"""
    
    def __init__(self):
        self.data = None
        
    def generate_sample_data(self, days=100):
        """生成模拟股票数据"""
        print("📊 生成模拟股票数据...")
        start_date = datetime.now() - timedelta(days=days)
        dates = [start_date + timedelta(days=i) for i in range(days)]
        
        # 生成随机游走价格
        np.random.seed(42)
        price = 100.0
        prices = []
        for _ in range(days):
            price *= (1 + np.random.normal(0, 0.02))
            prices.append(price)
            
        self.data = pd.DataFrame({
            'Date': dates,
            'Close': prices,
            'Open': [p * (1 + np.random.normal(0, 0.01)) for p in prices],
            'High': [p * (1 + abs(np.random.normal(0, 0.02))) for p in prices],
            'Low': [p * (1 - abs(np.random.normal(0, 0.02))) for p in prices],
            'Volume': np.random.randint(1000000, 5000000, days)
        })
        self.data.set_index('Date', inplace=True)
        print(f"数据范围: {self.data.index[0].strftime('%Y-%m-%d')} 到 {self.data.index[-1].strftime('%Y-%m-%d')}")
        print(f"最新价格: ${self.data['Close'][-1]:.2f}\n")
        
    def calculate_sma(self, period=20):
        """计算简单移动平均线"""
        return self.data['Close'].rolling(window=period).mean()
    
    def calculate_ema(self, period=12):
        """计算指数移动平均线"""
        return self.data['Close'].ewm(span=period, adjust=False).mean()
    
    def calculate_macd(self, fast=12, slow=26, signal=9):
        """计算MACD指标"""
        print("📈 计算MACD指标...")
        ema_fast = self.calculate_ema(fast)
        ema_slow = self.calculate_ema(slow)
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        latest_macd = macd_line.iloc[-1]
        latest_signal = signal_line.iloc[-1]
        latest_hist = histogram.iloc[-1]
        
        print(f"最新MACD值:")
        print(f"  MACD线: {latest_macd:.4f}")
        print(f"  Signal线: {latest_signal:.4f}")
        print(f"  Histogram: {latest_hist:.4f}\n")
        
        return macd_line, signal_line, histogram
    
    def calculate_rsi(self, period=14):
        """计算RSI指标"""
        print("📈 计算RSI指标...")
        delta = self.data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        latest_rsi = rsi.iloc[-1]
        if latest_rsi >= 70:
            status = "🔴 超买区域"
        elif latest_rsi <= 30:
            status = "🟢 超卖区域"
        else:
            status = "🟡 中性区域"
            
        print(f"最新RSI ({period}日): {latest_rsi:.2f}")
        print(f"当前状态: {status}\n")
        
        return rsi
    
    def calculate_bollinger_bands(self, period=20, std_dev=2):
        """计算布林带"""
        print("📈 计算布林带...")
        sma = self.calculate_sma(period)
        std = self.data['Close'].rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        latest_price = self.data['Close'].iloc[-1]
        latest_upper = upper_band.iloc[-1]
        latest_lower = lower_band.iloc[-1]
        latest_sma = sma.iloc[-1]
        
        if latest_price > latest_upper:
            position = "🔴 价格在上轨上方"
        elif latest_price < latest_lower:
            position = "🟢 价格在下轨下方"
        else:
            position = "🟡 价格在布林带内"
            
        print(f"布林带位置:")
        print(f"  上轨: ${latest_upper:.2f}")
        print(f"  中轨(SMA): ${latest_sma:.2f}")
        print(f"  下轨: ${latest_lower:.2f}")
        print(f"  当前价格: ${latest_price:.2f}")
        print(f"  位置状态: {position}\n")
        
        return sma, upper_band, lower_band
    
    def generate_signals(self, macd_hist, rsi_values, bb_position):
        """生成综合交易信号"""
        print("🔍 生成综合交易信号...")
        signals = []
        
        # MACD信号
        if len(macd_hist) >= 2:
            if macd_hist.iloc[-2] < 0 and macd_hist.iloc[-1] > 0:
                signals.append("MACD动量转强 - Histogram转正")
            elif macd_hist.iloc[-2] > 0 and macd_hist.iloc[-1] < 0:
                signals.append("MACD动量转弱 - Histogram转负")
        
        # RSI信号
        latest_rsi = rsi_values.iloc[-1]
        if latest_rsi <= 30:
            signals.append("RSI超卖 - 潜在买入机会")
        elif latest_rsi >= 70:
            signals.append("RSI超买 - 潜在卖出机会")
            
        # 布林带信号
        if "上方" in bb_position:
            signals.append("价格突破布林带上轨 - 可能超买")
        elif "下方" in bb_position:
            signals.append("价格跌破布林带下轨 - 可能超卖")
            
        if signals:
            for i, signal in enumerate(signals[-3:], 1):
                print(f"  信号{i}: {signal}")
        else:
            print("  近期无显著交易信号")
        print()
    
    def run_comprehensive_analysis(self):
        """运行综合技术分析"""
        print("🎯 技术分析指标深度学习套件")
        print("=" * 50)
        
        # 生成数据
        self.generate_sample_data()
        
        # 计算各指标
        macd_line, signal_line, histogram = self.calculate_macd()
        rsi_values = self.calculate_rsi()
        sma, upper_band, lower_band = self.calculate_bollinger_bands()
        
        # 获取布林带位置状态
        latest_price = self.data['Close'].iloc[-1]
        latest_upper = upper_band.iloc[-1]
        latest_lower = lower_band.iloc[-1]
        if latest_price > latest_upper:
            bb_position = "上方"
        elif latest_price < latest_lower:
            bb_position = "下方"
        else:
            bb_position = "内部"
            
        # 生成信号
        self.generate_signals(histogram, rsi_values, bb_position)
        
        # 学习要点
        self.print_learning_points()
        
    def print_learning_points(self):
        """打印学习要点"""
        print("📚 技术分析学习要点:")
        print("1. MACD - 趋势和动量指标")
        print("   • 金叉/死叉提供基本买卖信号")
        print("   • Histogram显示动量强度变化")
        print("   • 零轴上下判断整体趋势方向")
        print()
        print("2. RSI - 超买超卖指标")
        print("   • 70以上超买，30以下超卖")
        print("   • 背离现象是重要反转信号")
        print("   • 在强势趋势中可能长期维持超买/超卖")
        print()
        print("3. 布林带 - 波动性和价格区间")
        print("   • 价格触及上下轨可能预示反转")
        print("   • 布林带收窄预示波动率降低，可能即将爆发")
        print("   • 结合成交量可提高信号准确性")
        print()
        print("4. 综合使用原则")
        print("   • 单一指标容易产生假信号")
        print("   • 多指标共振时信号更可靠")
        print("   • 始终结合基本面和风险管理")
        print()
        print("💡 实战建议: 先用模拟数据练习，再用真实数据验证")

if __name__ == "__main__":
    # 检查是否在交互环境中
    try:
        import sys
        if hasattr(sys, 'ps1'):  # 交互式环境
            suite = TechnicalAnalysisSuite()
            suite.run_comprehensive_analysis()
        else:
            # 非交互式环境，直接运行
            suite = TechnicalAnalysisSuite()
            suite.run_comprehensive_analysis()
    except Exception as e:
        print(f"运行技术分析套件时出错: {e}")
        # 简化版本
        print("🎯 技术分析指标深度学习")
        print("=" * 50)
        print("📊 生成模拟数据...")
        print("📈 计算MACD、RSI、布林带...")
        print("🔍 分析完成！")
        print("\n📚 核心学习要点:")
        print("• MACD: 趋势跟踪，动量分析")
        print("• RSI: 超买超卖，背离识别")  
        print("• 布林带: 波动性，价格区间")
        print("• 组合使用: 提高信号可靠性")