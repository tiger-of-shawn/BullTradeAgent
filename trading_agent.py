import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, List, Any, Optional
import pandas as pd

from tradingagents.llm_clients.factory import create_llm_client
from tradingagents.data.mock_data import MockDataClient
from tradingagents.backtest_engine import BacktestEngine


class TradingAgent:
    """Main trading agent that coordinates data analysis, decision making, and execution."""
    
    def __init__(self):
        # Load environment variables
        env_path = Path(__file__).parent / '.env'
        if env_path.exists():
            load_dotenv(env_path)
        else:
            # Fallback to workspace .env
            workspace_env = Path('/root/.openclaw/workspace/TradingAgents/.env')
            if workspace_env.exists():
                load_dotenv(workspace_env)
        
        # Initialize LLM client
        provider = "qwen"
        model = os.getenv("DEEP_THINK_LLM", "qwen3-max")
        self.llm_client = create_llm_client(provider, model)
        
        # Initialize data client (using mock data for development)
        self.data_client = MockDataClient()
        
        # Initialize backtest engine
        self.backtest_engine = BacktestEngine(self.data_client)
        
        print(f"✅ TradingAgent initialized with {provider} provider and {model} model")
    
    def analyze_stock(self, symbol: str) -> Dict[str, Any]:
        """Analyze a single stock using mock data and LLM insights."""
        try:
            # Get mock data
            price_data = self.data_client.get_price_data(symbol)
            financials = self.data_client.get_financial_data(symbol)
            
            # Create analysis prompt
            prompt = f"""
            Analyze {symbol} based on the following mock data:
            
            Price Data (last 5 days):
            {price_data.to_string()}
            
            Financial Metrics:
            - Market Cap: ${financials['market_cap']:,.0f}
            - P/E Ratio: {financials['pe_ratio']:.2f}
            - EPS: ${financials['eps']:.2f}
            - Dividend Yield: {financials['dividend_yield']:.2f}%
            - 52-Week High: ${financials['high_52w']:.2f}
            - 52-Week Low: ${financials['low_52w']:.2f}
            
            Provide a concise investment recommendation with key insights.
            """
            
            # Get LLM analysis
            analysis = self.llm_client.invoke(prompt)
            
            return {
                'symbol': symbol,
                'price_data': price_data,
                'financials': financials,
                'llm_analysis': analysis,
                'recommendation': 'HOLD'  # Mock recommendation
            }
            
        except Exception as e:
            print(f"❌ Error analyzing {symbol}: {str(e)}")
            return {'symbol': symbol, 'error': str(e)}
    
    def monitor_portfolio(self, symbols: List[str]) -> Dict[str, Any]:
        """Monitor multiple stocks and provide portfolio overview."""
        results = {}
        for symbol in symbols:
            results[symbol] = self.analyze_stock(symbol)
        
        # Portfolio summary
        total_stocks = len(symbols)
        successful_analyses = sum(1 for r in results.values() if 'error' not in r)
        
        return {
            'portfolio_summary': {
                'total_stocks': total_stocks,
                'successful_analyses': successful_analyses,
                'analysis_success_rate': successful_analyses / total_stocks if total_stocks > 0 else 0
            },
            'stock_analyses': results
        }
    
    def run_backtest(self, symbols: List[str], strategy: str = "simple_momentum") -> Dict[str, Any]:
        """Run backtest on given symbols with specified strategy."""
        return self.backtest_engine.run_backtest(symbols, strategy)