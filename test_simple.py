#!/usr/bin/env python3

import os
import sys

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tradingagents.graph.trading_graph import TradingAgentsGraph

def main():
    # Set up environment
    os.environ["OPENAI_API_KEY"] = "your-api-key-here"  # Replace with actual key
    
    # Create config
    config = {
        "llm_provider": "openai",
        "deep_think_llm": "gpt-4o-mini",
        "quick_think_llm": "gpt-4o-mini",
        "project_dir": ".",
        "max_debate_rounds": 1,
        "data_vendors": {
            "market_data_vendor": "yfinance",
            "news_data_vendor": "yfinance", 
            "fundamentals_data_vendor": "yfinance"
        }
    }
    
    # Initialize the graph
    try:
        graph = TradingAgentsGraph(config=config)
        print("TradingAgentsGraph initialized successfully!")
        print("Available tool nodes:", list(graph.tool_nodes.keys()))
    except Exception as e:
        print(f"Error initializing TradingAgentsGraph: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()