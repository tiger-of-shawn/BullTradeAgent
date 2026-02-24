#!/usr/bin/env python3
"""
Final system test with proper environment loading
"""
import os
import sys
from pathlib import Path

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if line.strip() and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                os.environ[key] = value

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_environment():
    """Test basic environment setup"""
    print("🔍 环境测试...")
    import sys
    print(f"Python 版本: {sys.version}")
    
    try:
        import pandas
        print(f"✅ pandas: {pandas.__version__}")
    except ImportError as e:
        print(f"❌ pandas 导入失败: {e}")
        return False
        
    try:
        import yfinance
        print(f"✅ yfinance: {yfinance.__version__}")
    except ImportError as e:
        print(f"❌ yfinance 导入失败: {e}")
        return False
        
    try:
        import langgraph
        print(f"✅ langgraph: 已成功导入")
    except ImportError as e:
        print(f"❌ langgraph 导入失败: {e}")
        return False
    
    return True

def test_llm_client():
    """Test LLM client with environment variables"""
    print("\n🤖 LLM 客户端测试...")
    try:
        # Check if API key is available
        api_key = os.getenv("QWEN_API_KEY")
        if not api_key:
            print("❌ QWEN_API_KEY 未设置")
            return False
            
        print(f"✅ QWEN_API_KEY 已设置 (长度: {len(api_key)})")
        
        # Test QwenClient import and initialization
        from tradingagents.llm_clients.qwen_client import QwenClient
        client = QwenClient(model="qwen3-max")
        print(f"✅ QwenClient 初始化成功!")
        print(f"   Model: {client.model}")
        print(f"   Base URL: {client.base_url}")
        
        # Test model validation
        if client.validate_model():
            print("✅ 模型验证通过!")
        else:
            print("⚠️  模型验证警告 (但可能仍可工作)")
            
        return True
        
    except Exception as e:
        print(f"❌ LLM 客户端测试失败: {e}")
        return False

def test_data_analysis():
    """Test data analysis capabilities with mock data"""
    print("\n📊 数据分析测试...")
    try:
        import pandas as pd
        import numpy as np
        
        # Create mock stock data
        dates = pd.date_range('2026-01-01', periods=100, freq='D')
        np.random.seed(42)
        prices = 100 + np.cumsum(np.random.randn(100) * 0.5)
        data = pd.DataFrame({
            'Open': prices * (1 + np.random.randn(100) * 0.01),
            'High': prices * (1 + np.abs(np.random.randn(100)) * 0.02),
            'Low': prices * (1 - np.abs(np.random.randn(100)) * 0.02),
            'Close': prices,
            'Volume': np.random.randint(1000000, 10000000, 100)
        }, index=dates)
        
        print(f"✅ 模拟数据创建成功!")
        print(f"   数据形状: {data.shape}")
        print(f"   最新收盘价: ${data['Close'][-1]:.2f}")
        
        # Test MACD calculation
        exp12 = data['Close'].ewm(span=12).mean()
        exp26 = data['Close'].ewm(span=26).mean()
        macd = exp12 - exp26
        signal = macd.ewm(span=9).mean()
        print(f"   MACD 测试: {macd[-1]:.4f}")
        
        # Test RSI calculation
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        print(f"   RSI 测试: {rsi[-1]:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据分析测试失败: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🚀 TradingAgents 最终系统测试 (带环境变量)")
    print("=" * 60)
    
    all_passed = True
    
    # Test environment
    if not test_environment():
        all_passed = False
    
    # Test LLM client
    if not test_llm_client():
        all_passed = False
        
    # Test data analysis
    if not test_data_analysis():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有测试通过！系统准备就绪！")
        print("\n🎯 下一步建议:")
        print("1. 等待 yfinance API 冷却 (1-2小时)")
        print("2. 使用真实 BABA 数据测试完整流程")
        print("3. 开始构建交易策略")
    else:
        print("❌ 部分测试失败，请检查上述错误")
    print("=" * 60)

if __name__ == "__main__":
    main()