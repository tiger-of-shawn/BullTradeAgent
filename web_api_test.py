#!/usr/bin/env python3
"""
Simple Web API for Testing TradingAgents
"""
import os
import sys
import json
from flask import Flask, request, jsonify
from datetime import datetime

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import our custom SimpleToolNode
from tradingagents.graph.trading_graph import SimpleToolNode

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

@app.route('/test-trading', methods=['POST'])
def test_trading():
    try:
        data = request.get_json()
        symbol = data.get('symbol', 'BABA')
        date = data.get('date', '2024-05-10')
        
        # This is a simplified test - in reality we would need to set up the full graph
        result = {
            "symbol": symbol,
            "date": date,
            "status": "test_setup_complete",
            "message": "Trading agents system ready for testing with SimpleToolNode"
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)