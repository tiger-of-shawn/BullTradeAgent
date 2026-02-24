#!/usr/bin/env python3
"""
Multi-Stock Monitor for TradingAgents
Monitors multiple stocks simultaneously using mock data or real data sources.
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd

from data_clients.mock_data_client import MockDataClient
from trading_agent import TradingAgent


class MultiStockMonitor:
    """Monitor multiple stocks and generate trading signals."""
    
    def __init__(self, symbols: List[str], use_mock: bool = True):
        self.symbols = symbols
        self.use_mock = use_mock
        self.data_client = MockDataClient() if use_mock else None
        self.agents: Dict[str, TradingAgent] = {}
        self.portfolio = {
            'cash': 100000.0,
            'positions': {},
            'total_value': 100000.0
        }
        
    async def initialize_agents(self):
        """Initialize trading agents for each symbol."""
        for symbol in self.symbols:
            self.agents[symbol] = TradingAgent(symbol)
            
    async def get_market_data(self, symbol: str) -> Dict:
        """Get current market data for a symbol."""
        if self.use_mock:
            return self.data_client.get_stock_data(symbol)
        else:
            # TODO: Implement real data source integration
            return self.data_client.get_stock_data(symbol)
            
    async def analyze_symbol(self, symbol: str) -> Dict:
        """Analyze a single symbol and return trading signal."""
        try:
            market_data = await self.get_market_data(symbol)
            agent = self.agents[symbol]
            
            # Get analysis from trading agent
            analysis = await agent.analyze(market_data)
            
            return {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'market_data': market_data,
                'analysis': analysis,
                'signal': analysis.get('recommendation', 'HOLD')
            }
        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            return {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'signal': 'ERROR'
            }
            
    async def monitor_all_stocks(self) -> List[Dict]:
        """Monitor all stocks and return combined analysis."""
        tasks = [self.analyze_symbol(symbol) for symbol in self.symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        processed_results = []
        for result in results:
            if isinstance(result, Exception):
                processed_results.append({
                    'error': str(result),
                    'signal': 'ERROR'
                })
            else:
                processed_results.append(result)
                
        return processed_results
        
    def calculate_portfolio_value(self, stock_prices: Dict[str, float]) -> float:
        """Calculate total portfolio value based on current prices."""
        total_value = self.portfolio['cash']
        for symbol, position in self.portfolio['positions'].items():
            if symbol in stock_prices:
                total_value += position['shares'] * stock_prices[symbol]
        return total_value
        
    async def run_monitoring_cycle(self) -> Dict:
        """Run a complete monitoring cycle."""
        print(f"\n{'='*60}")
        print(f"📊 Multi-Stock Monitoring Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Get all stock analyses
        analyses = await self.monitor_all_stocks()
        
        # Extract current prices for portfolio calculation
        current_prices = {}
        for analysis in analyses:
            if 'market_data' in analysis:
                current_prices[analysis['symbol']] = analysis['market_data']['price']
                
        # Update portfolio value
        self.portfolio['total_value'] = self.calculate_portfolio_value(current_prices)
        
        # Display results
        for analysis in analyses:
            if 'error' in analysis:
                print(f"\n❌ {analysis['symbol']}: Error - {analysis['error']}")
                continue
                
            symbol = analysis['symbol']
            market_data = analysis['market_data']
            rec = analysis['analysis']
            
            print(f"\n📈 {symbol} Analysis:")
            print(f"   Current Price: ${market_data['price']:.2f}")
            print(f"   Recommendation: {rec.get('recommendation', 'N/A')}")
            print(f"   Confidence: {rec.get('confidence', 'N/A')}")
            print(f"   RSI: {market_data.get('rsi', 'N/A')}")
            print(f"   MACD Signal: {market_data.get('macd_signal', 'N/A')}")
            
        print(f"\n💰 Portfolio Summary:")
        print(f"   Cash: ${self.portfolio['cash']:,.2f}")
        print(f"   Total Value: ${self.portfolio['total_value']:,.2f}")
        print(f"   Positions: {len(self.portfolio['positions'])}")
        
        return {
            'timestamp': datetime.now().isoformat(),
            'analyses': analyses,
            'portfolio': self.portfolio.copy()
        }


async def main():
    """Main function to demonstrate multi-stock monitoring."""
    # Define symbols to monitor
    symbols = ['BABA', 'AAPL', 'GOOGL', 'TSLA', 'MSFT']
    
    # Initialize monitor
    monitor = MultiStockMonitor(symbols, use_mock=True)
    await monitor.initialize_agents()
    
    # Run several monitoring cycles
    for cycle in range(3):
        print(f"\n🔄 Running monitoring cycle {cycle + 1}/3")
        result = await monitor.run_monitoring_cycle()
        
        # Wait before next cycle (in real scenario, this would be longer)
        if cycle < 2:
            await asyncio.sleep(2)
    
    print("\n✅ Multi-stock monitoring demo completed!")


if __name__ == "__main__":
    asyncio.run(main())