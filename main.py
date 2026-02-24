#!/usr/bin/env python3
"""
TradingAgents - 主应用入口
使用模拟数据进行完整的交易系统演示
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from tradingagents.trading_agent import TradingAgent
from tradingagents.data.simulated_data_factory import SimulatedDataFactory


def main():
    """主函数"""
    print("🚀 启动 TradingAgents 系统...")
    print("=" * 60)
    
    # 创建模拟数据工厂
    data_factory = SimulatedDataFactory()
    
    # 创建交易代理
    agent = TradingAgent(data_factory=data_factory)
    
    # 测试股票列表
    test_stocks = ['BABA', 'AAPL', 'TSLA', 'GOOGL', 'MSFT']
    
    print("\n📊 多股票监控演示:")
    print("-" * 40)
    
    # 获取多股票数据
    multi_data = agent.get_multiple_stock_data(test_stocks)
    
    for symbol, data in multi_data.items():
        if data:
            print(f"\n📈 {symbol}:")
            print(f"  最新价格: ${data['latest_price']:.2f}")
            print(f"  变化: {data['change_pct']:+.2f}%")
            print(f"  成交量: {data['volume']:,}")
        else:
            print(f"\n❌ {symbol}: 数据获取失败")
    
    print("\n" + "=" * 60)
    print("🎯 回测引擎演示:")
    print("-" * 40)
    
    # 运行回测
    backtest_results = agent.run_backtest(
        symbols=['BABA', 'AAPL'],
        strategy='moving_average',
        initial_capital=10000,
        start_date='2024-01-01',
        end_date='2024-12-31'
    )
    
    print(f"\n💰 初始资金: ${backtest_results['initial_capital']:,.2f}")
    print(f"💰 最终价值: ${backtest_results['final_value']:,.2f}")
    print(f"📈 总回报: {backtest_results['total_return']:.2f}%")
    print(f"📊 年化回报: {backtest_results['annualized_return']:.2f}%")
    print(f"📉 最大回撤: {backtest_results['max_drawdown']:.2f}%")
    
    print("\n" + "=" * 60)
    print("✅ TradingAgents 系统演示完成!")
    print("💡 提示: 当您获得 Alpha Vantage API 密钥后，")
    print("   只需更新 .env 文件即可切换到真实数据源!")


if __name__ == "__main__":
    main()