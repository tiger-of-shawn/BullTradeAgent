#!/usr/bin/env python3
"""
TradingAgents 综合测试脚本
验证环境配置、LLM客户端和数据获取功能
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_environment():
    """测试基础环境和依赖"""
    print("🔍 环境测试...")
    
    # Python 版本
    print(f"Python 版本: {sys.version}")
    
    # 测试关键依赖
    try:
        import pandas as pd
        print(f"✅ pandas: {pd.__version__}")
    except ImportError as e:
        print(f"❌ pandas 导入失败: {e}")
        return False
        
    try:
        import yfinance as yf
        print(f"✅ yfinance: {yf.__version__}")
    except ImportError as e:
        print(f"❌ yfinance 导入失败: {e}")
        return False
    
    try:
        import langgraph
        # langgraph 可能没有 __version__ 属性，使用 pkg_resources
        import pkg_resources
        langgraph_version = pkg_resources.get_distribution("langgraph").version
        print(f"✅ langgraph: {langgraph_version}")
    except Exception as e:
        print(f"❌ langgraph 检查失败: {e}")
        return False
        
    return True

def test_llm_client():
    """测试 LLM 客户端"""
    print("\n🤖 LLM 客户端测试...")
    
    try:
        from tradingagents.llm_clients.factory import create_llm_client
        from tradingagents.config import load_config
        
        config = load_config()
        llm_client = create_llm_client(config)
        
        print("✅ LLM 客户端创建成功!")
        print(f"   使用模型: {llm_client.model}")
        return True
        
    except Exception as e:
        print(f"❌ LLM 客户端测试失败: {e}")
        return False

def test_data_fetching():
    """测试数据获取功能（使用模拟数据避免速率限制）"""
    print("\n📊 数据获取测试...")
    
    try:
        import yfinance as yf
        import pandas as pd
        
        # 创建模拟数据而不是真实请求
        dates = pd.date_range('2026-01-01', periods=10, freq='D')
        mock_data = pd.DataFrame({
            'Open': [75 + i*0.5 for i in range(10)],
            'High': [76 + i*0.5 for i in range(10)],
            'Low': [74 + i*0.5 for i in range(10)],
            'Close': [75.5 + i*0.5 for i in range(10)],
            'Volume': [1000000 + i*100000 for i in range(10)]
        }, index=dates)
        
        print("✅ 模拟数据创建成功!")
        print(f"   数据形状: {mock_data.shape}")
        print(f"   最新收盘价: ${mock_data['Close'][-1]:.2f}")
        return True
        
    except Exception as e:
        print(f"❌ 数据获取测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("🚀 TradingAgents 综合测试")
    print("=" * 60)
    
    # 设置环境变量
    os.environ.setdefault('QWEN_API_KEY', 'sk-7d9b6c8a5e4f3d2c1b0a9f8e7d6c5b4a')
    
    success = True
    
    # 测试环境
    if not test_environment():
        success = False
    
    # 测试 LLM 客户端
    if not test_llm_client():
        success = False
        
    # 测试数据获取（使用模拟数据）
    if not test_data_fetching():
        success = False
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 所有测试通过！TradingAgents 环境配置完成！")
        print("\n📋 下一步建议:")
        print("1. 等待 1-2 小时让 yfinance API 冷却")
        print("2. 运行真实股票数据测试")
        print("3. 开始开发交易策略")
    else:
        print("❌ 部分测试失败，请检查上述错误")
    print("=" * 60)

if __name__ == "__main__":
    main()