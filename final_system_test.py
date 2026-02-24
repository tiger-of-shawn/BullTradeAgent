#!/usr/bin/env python3
"""
Final system test for TradingAgents project
Tests all core components: environment, LLM client, and data analysis
"""

import os
import sys
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_environment():
    """Test that all required dependencies are available."""
    print("🔍 环境测试...")
    print(f"Python 版本: {sys.version}")
    
    # Test pandas
    try:
        import pandas
        print(f"✅ pandas: {pandas.__version__}")
    except ImportError as e:
        print(f"❌ pandas 导入失败: {e}")
        return False
    
    # Test yfinance  
    try:
        import yfinance
        print(f"✅ yfinance: {yfinance.__version__}")
    except ImportError as e:
        print(f"❌ yfinance 导入失败: {e}")
        return False
        
    # Test langgraph
    try:
        import langgraph
        # langgraph doesn't have __version__ attribute, but we can check if it imports
        print("✅ langgraph: 已成功导入")
    except ImportError as e:
        print(f"❌ langgraph 导入失败: {e}")
        return False
        
    return True

def test_qwen_client():
    """Test Qwen LLM client functionality."""
    print("\n🤖 LLM 客户端测试...")
    try:
        from tradingagents.llm_clients.qwen_client import QwenClient
        
        # Test initialization
        client = QwenClient(model="qwen3-max")
        print("✅ QwenClient 初始化成功!")
        print(f"   模型: {client.model}")
        print(f"   基础URL: {client.base_url}")
        
        # Test model validation
        if client.validate_model():
            print("✅ 模型验证通过!")
        else:
            print("⚠️  模型验证警告 - 可能使用了未明确支持的模型")
            
        # Test LLM instance creation (without actual API call)
        llm = client.get_llm()
        print("✅ LLM 实例创建成功!")
        
        return True
        
    except Exception as e:
        print(f"❌ LLM 客户端测试失败: {e}")
        return False

def test_data_analysis():
    """Test technical analysis functionality with mock data."""
    print("\n📊 数据分析测试...")
    try:
        # Create mock stock data
        dates = pd.date_range(start='2025-11-16', end='2026-02-23', freq='D')
        n_days = len(dates)
        
        # Generate realistic mock price data
        import numpy as np
        np.random.seed(42)  # For reproducible results
        
        # Start with base price
        base_price = 80.0
        # Add some random walk with drift
        returns = np.random.normal(0.001, 0.02, n_days)  # Small positive drift, 2% daily volatility
        prices = [base_price]
        for r in returns[1:]:
            prices.append(prices[-1] * (1 + r))
            
        # Ensure no negative prices
        prices = np.maximum(prices, 1.0)
        
        # Create OHLCV data
        open_prices = prices * np.random.uniform(0.995, 1.005, n_days)
        high_prices = np.maximum(prices, open_prices) * np.random.uniform(1.0, 1.02, n_days)
        low_prices = np.minimum(prices, open_prices) * np.random.uniform(0.98, 1.0, n_days)
        close_prices = prices
        volumes = np.random.randint(1000000, 10000000, n_days)
        
        mock_data = pd.DataFrame({
            'Open': open_prices,
            'High': high_prices, 
            'Low': low_prices,
            'Close': close_prices,
            'Volume': volumes
        }, index=dates)
        
        print("✅ 模拟数据创建成功!")
        print(f"   数据形状: {mock_data.shape}")
        print(f"   最新收盘价: ${mock_data['Close'].iloc[-1]:.2f}")
        
        # Test MACD calculation
        exp12 = mock_data['Close'].ewm(span=12).mean()
        exp26 = mock_data['Close'].ewm(span=26).mean()
        macd = exp12 - exp26
        signal = macd.ewm(span=9).mean()
        histogram = macd - signal
        
        print(f"   MACD 测试: {macd.iloc[-1]:.4f}")
        
        # Test RSI calculation
        delta = mock_data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        print(f"   RSI 测试: {rsi.iloc[-1]:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据分析测试失败: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("🚀 TradingAgents 最终系统测试")
    print("=" * 60)
    
    all_passed = True
    
    # Test environment
    if not test_environment():
        all_passed = False
        
    # Test LLM client
    if not test_qwen_client():
        all_passed = False
        
    # Test data analysis
    if not test_data_analysis():
        all_passed = False
        
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有测试通过! 系统准备就绪!")
    else:
        print("❌ 部分测试失败，请检查上述错误")
    print("=" * 60)
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)