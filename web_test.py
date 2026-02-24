#!/usr/bin/env python3

import os
import sys
import json
from flask import Flask, request, jsonify
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import our custom SimpleToolNode
from simple_tool_node import SimpleToolNode

# Mock the TradingAgentsGraph class since we can't use the real one
class MockTradingAgentsGraph:
    def __init__(self, config):
        self.config = config
        self.tools = []
        
    def add_tools(self, tools):
        self.tools.extend(tools)
        return self
        
    def compile(self):
        return self
        
    def invoke(self, input_data):
        # Mock response for testing
        return {
            "final_decision": "BUY",
            "reasoning": "Mock analysis based on historical data",
            "confidence": 0.85,
            "timestamp": datetime.now().isoformat()
        }

app = Flask(__name__)

@app.route('/analyze', methods=['POST'])
def analyze_stock():
    try:
        data = request.get_json()
        symbol = data.get('symbol', 'BABA')
        date = data.get('date', '2024-05-10')
        
        # Mock configuration
        config = {
            "llm_provider": "openai",
            "deep_think_llm": "gpt-4o-mini",
            "quick_think_llm": "gpt-4o-mini",
            "data_vendors": ["yfinance"],
            "max_debate_rounds": 1
        }
        
        # Create mock graph
        graph = MockTradingAgentsGraph(config)
        
        # Mock tools
        tools = [
            {"name": "get_stock_data", "description": "Get stock data from yfinance"},
            {"name": "analyze_trend", "description": "Analyze stock trend"},
            {"name": "generate_report", "description": "Generate trading report"}
        ]
        
        # Add tools using our SimpleToolNode
        tool_node = SimpleToolNode(tools)
        graph_with_tools = graph.add_tools(tools)
        
        # Mock input
        input_data = {
            "symbol": symbol,
            "date": date,
            "task": "Analyze stock and provide trading recommendation"
        }
        
        # Get result
        result = graph_with_tools.invoke(input_data)
        
        return jsonify({
            "status": "success",
            "result": result
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "python_version": sys.version})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)