import asyncio
import logging
from typing import List, Dict, Any
from .trading_agent import TradingAgent

class MultiStockMonitor:
    """多股票监控器"""
    
    def __init__(self, symbols: List[str], llm_client=None):
        self.symbols = symbols
        self.llm_client = llm_client
        self.agents = {}
        self.logger = logging.getLogger(__name__)
        
    async def initialize_agents(self):
        """初始化所有股票代理"""
        for symbol in self.symbols:
            try:
                agent = TradingAgent(symbol, self.llm_client)
                await agent.initialize()
                self.agents[symbol] = agent
                self.logger.info(f"Initialized agent for {symbol}")
            except Exception as e:
                self.logger.error(f"Failed to initialize agent for {symbol}: {e}")
                
    async def monitor_all(self) -> Dict[str, Any]:
        """监控所有股票并生成综合报告"""
        results = {}
        
        # 并行获取所有股票数据
        tasks = []
        for symbol, agent in self.agents.items():
            task = agent.get_market_analysis()
            tasks.append(task)
            
        analyses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        for i, symbol in enumerate(self.symbols):
            if isinstance(analyses[i], Exception):
                results[symbol] = {"error": str(analyses[i])}
            else:
                results[symbol] = analyses[i]
                
        return results
        
    async def generate_portfolio_summary(self, analyses: Dict[str, Any]) -> str:
        """生成投资组合摘要"""
        if not self.llm_client:
            return "No LLM client available for portfolio summary"
            
        # 准备分析数据
        analysis_text = ""
        for symbol, analysis in analyses.items():
            if "error" not in analysis:
                analysis_text += f"\n{symbol}:\n"
                analysis_text += f"- Current Price: ${analysis.get('current_price', 'N/A')}\n"
                analysis_text += f"- Recommendation: {analysis.get('recommendation', 'N/A')}\n"
                analysis_text += f"- Confidence: {analysis.get('confidence', 'N/A')}\n"
        
        prompt = f"""Based on the following stock analyses, provide a comprehensive portfolio summary and overall investment recommendation:

{analysis_text}

Provide your response in Chinese, focusing on:
1. Overall market sentiment
2. Best performing stocks
3. Risk assessment
4. General investment advice"""

        try:
            response = await self.llm_client.generate(prompt)
            return response
        except Exception as e:
            self.logger.error(f"Failed to generate portfolio summary: {e}")
            return f"Error generating summary: {e}"