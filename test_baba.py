from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Create a custom config for testing
config = DEFAULT_CONFIG.copy()
config["deep_think_llm"] = "gpt-4o-mini"
config["quick_think_llm"] = "gpt-4o-mini"
config["max_debate_rounds"] = 1  # Keep it simple for testing

# Configure data vendors to use yfinance (no extra API keys needed)
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance", 
    "fundamental_data": "yfinance",
    "news_data": "yfinance",
}

# Initialize with custom config
print("Initializing TradingAgents for BABA (Alibaba)...")
ta = TradingAgentsGraph(debug=True, config=config)

# Test with Alibaba stock (BABA)
print("\nAnalyzing BABA stock...")
_, decision = ta.propagate("BABA", "2024-05-10")
print(f"\nDecision: {decision}")