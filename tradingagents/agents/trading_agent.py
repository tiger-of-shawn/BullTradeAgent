import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from tradingagents.llm_clients.factory import create_llm_client
from tradingagents.data.factory import create_data_client
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

# 加载环境变量
load_dotenv()

class TradingState(TypedDict):
    """交易状态定义"""
    stock_symbols: list[str]
    current_analysis: dict
    trading_signals: dict
    portfolio_value: float
    risk_level: str

class TradingAgent:
    """主交易代理"""
    
    def __init__(self):
        self.llm_client = create_llm_client()
        self.data_client = create_data_client()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """构建交易决策图"""
        workflow = StateGraph(TradingState)
        
        # 添加节点
        workflow.add_node("fetch_data", self._fetch_market_data)
        workflow.add_node("analyze_trends", self._analyze_market_trends)
        workflow.add_node("generate_signals", self._generate_trading_signals)
        workflow.add_node("risk_assessment", self._assess_risk)
        workflow.add_node("execute_strategy", self._execute_trading_strategy)
        
        # 设置入口点
        workflow.set_entry_point("fetch_data")
        
        # 定义边
        workflow.add_edge("fetch_data", "analyze_trends")
        workflow.add_edge("analyze_trends", "generate_signals")
        workflow.add_edge("generate_signals", "risk_assessment")
        workflow.add_edge("risk_assessment", "execute_strategy")
        workflow.add_edge("execute_strategy", END)
        
        return workflow.compile()
    
    def _fetch_market_data(self, state: TradingState):
        """获取市场数据"""
        print("📈 获取市场数据...")
        symbols = state.get("stock_symbols", ["BABA", "AAPL", "TSLA"])
        
        market_data = {}
        for symbol in symbols:
            data = self.data_client.get_stock_data(symbol)
            market_data[symbol] = data
        
        return {
            **state,
            "current_analysis": market_data
        }
    
    def _analyze_market_trends(self, state: TradingState):
        """分析市场趋势"""
        print("📊 分析市场趋势...")
        analysis = {}
        
        for symbol, data in state["current_analysis"].items():
            # 使用 LLM 进行分析
            prompt = f"""
            分析股票 {symbol} 的技术指标：
            - 当前价格: ${data['price']}
            - 52周高点: ${data['high_52w']}
            - 52周低点: ${data['low_52w']}
            - RSI: {data['rsi']}
            - MACD: {data['macd']}
            
            请提供简短的市场趋势分析（100字以内）。
            """
            
            response = self.llm_client.invoke(prompt)
            analysis[symbol] = response
            
        return {
            **state,
            "current_analysis": analysis
        }
    
    def _generate_trading_signals(self, state: TradingState):
        """生成交易信号"""
        print("🎯 生成交易信号...")
        signals = {}
        
        for symbol, analysis in state["current_analysis"].items():
            # 简单的信号生成逻辑
            if "上涨" in analysis or "买入" in analysis:
                signals[symbol] = "BUY"
            elif "下跌" in analysis or "卖出" in analysis:
                signals[symbol] = "SELL"
            else:
                signals[symbol] = "HOLD"
                
        return {
            **state,
            "trading_signals": signals
        }
    
    def _assess_risk(self, state: TradingState):
        """风险评估"""
        print("⚠️  风险评估...")
        risk_level = "MEDIUM"  # 默认中等风险
        
        buy_count = sum(1 for signal in state["trading_signals"].values() if signal == "BUY")
        sell_count = sum(1 for signal in state["trading_signals"].values() if signal == "SELL")
        
        if buy_count > len(state["trading_signals"]) * 0.7:
            risk_level = "HIGH"
        elif sell_count > len(state["trading_signals"]) * 0.7:
            risk_level = "LOW"
            
        return {
            **state,
            "risk_level": risk_level
        }
    
    def _execute_trading_strategy(self, state: TradingState):
        """执行交易策略"""
        print("🚀 执行交易策略...")
        portfolio_value = 100000.0  # 初始资金
        
        # 模拟执行
        execution_results = {}
        for symbol, signal in state["trading_signals"].items():
            execution_results[symbol] = {
                "action": signal,
                "status": "SIMULATED",
                "portfolio_impact": "N/A"
            }
            
        return {
            **state,
            "portfolio_value": portfolio_value,
            "execution_results": execution_results
        }
    
    def run(self, stock_symbols=None):
        """运行交易代理"""
        if stock_symbols is None:
            stock_symbols = ["BABA", "AAPL", "TSLA"]
            
        initial_state = {
            "stock_symbols": stock_symbols,
            "current_analysis": {},
            "trading_signals": {},
            "portfolio_value": 0.0,
            "risk_level": "UNKNOWN"
        }
        
        result = self.graph.invoke(initial_state)
        return result

if __name__ == "__main__":
    agent = TradingAgent()
    result = agent.run()
    print("\n✅ 交易代理执行完成！")
    print(f"最终风险等级: {result['risk_level']}")
    print(f"交易信号: {result['trading_signals']}")