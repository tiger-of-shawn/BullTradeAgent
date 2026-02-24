#!/usr/bin/env python3
"""
Backtesting Engine for Trading Agents
Supports historical simulation with mock data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from data_clients.mock_data_client import MockDataClient

class BacktestEngine:
    """Historical backtesting engine for trading strategies"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.data_client = MockDataClient()
        self.portfolio_history = []
        self.trade_history = []
        
    def run_backtest(self, 
                    symbols: List[str], 
                    start_date: str, 
                    end_date: str,
                    strategy_func) -> Dict:
        """
        Run backtest on given symbols and date range
        
        Args:
            symbols: List of stock symbols to test
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format  
            strategy_func: Function that takes (symbol, current_data, portfolio) and returns action
        """
        # Initialize portfolio
        portfolio = {
            'cash': self.initial_capital,
            'positions': {},  # symbol -> {'shares': int, 'avg_cost': float}
            'total_value': self.initial_capital
        }
        
        # Get date range
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        current_date = start_dt
        
        # Main backtesting loop
        while current_date <= end_dt:
            date_str = current_date.strftime('%Y-%m-%d')
            
            # Get current market data for all symbols
            market_data = {}
            for symbol in symbols:
                try:
                    price_data = self.data_client.get_daily_price(symbol, date_str)
                    market_data[symbol] = price_data
                except Exception as e:
                    print(f"Warning: No data for {symbol} on {date_str}: {e}")
                    continue
            
            if not market_data:
                current_date += timedelta(days=1)
                continue
                
            # Update portfolio value
            self._update_portfolio_value(portfolio, market_data)
            
            # Record portfolio state
            self.portfolio_history.append({
                'date': date_str,
                'cash': portfolio['cash'],
                'positions': portfolio['positions'].copy(),
                'total_value': portfolio['total_value']
            })
            
            # Execute trading strategy for each symbol
            for symbol in symbols:
                if symbol in market_data:
                    action = strategy_func(symbol, market_data[symbol], portfolio)
                    if action:
                        self._execute_trade(action, symbol, market_data[symbol], portfolio)
                        self.trade_history.append({
                            'date': date_str,
                            'symbol': symbol,
                            'action': action,
                            'price': market_data[symbol]['close'],
                            'portfolio_value': portfolio['total_value']
                        })
            
            current_date += timedelta(days=1)
        
        return self._generate_performance_report()
    
    def _update_portfolio_value(self, portfolio: Dict, market_data: Dict):
        """Update total portfolio value based on current market prices"""
        total_value = portfolio['cash']
        
        for symbol, position in portfolio['positions'].items():
            if symbol in market_data:
                current_price = market_data[symbol]['close']
                total_value += position['shares'] * current_price
        
        portfolio['total_value'] = total_value
    
    def _execute_trade(self, action: str, symbol: str, price_data: Dict, portfolio: Dict):
        """Execute buy/sell trade"""
        current_price = price_data['close']
        
        if action == 'buy':
            # Buy as much as possible with available cash
            shares_to_buy = int(portfolio['cash'] // current_price)
            if shares_to_buy > 0:
                cost = shares_to_buy * current_price
                portfolio['cash'] -= cost
                
                if symbol not in portfolio['positions']:
                    portfolio['positions'][symbol] = {'shares': 0, 'avg_cost': 0.0}
                
                # Update average cost
                old_shares = portfolio['positions'][symbol]['shares']
                old_cost = portfolio['positions'][symbol]['avg_cost']
                new_shares = old_shares + shares_to_buy
                new_avg_cost = (old_shares * old_cost + cost) / new_shares
                
                portfolio['positions'][symbol]['shares'] = new_shares
                portfolio['positions'][symbol]['avg_cost'] = new_avg_cost
                
        elif action == 'sell':
            # Sell all shares
            if symbol in portfolio['positions'] and portfolio['positions'][symbol]['shares'] > 0:
                shares_to_sell = portfolio['positions'][symbol]['shares']
                proceeds = shares_to_sell * current_price
                portfolio['cash'] += proceeds
                del portfolio['positions'][symbol]
    
    def _generate_performance_report(self) -> Dict:
        """Generate comprehensive performance report"""
        if not self.portfolio_history:
            return {'error': 'No portfolio history to analyze'}
        
        initial_value = self.portfolio_history[0]['total_value']
        final_value = self.portfolio_history[-1]['total_value']
        total_return = (final_value - initial_value) / initial_value * 100
        
        # Calculate daily returns
        daily_returns = []
        for i in range(1, len(self.portfolio_history)):
            prev_value = self.portfolio_history[i-1]['total_value']
            curr_value = self.portfolio_history[i]['total_value']
            daily_return = (curr_value - prev_value) / prev_value
            daily_returns.append(daily_return)
        
        if daily_returns:
            volatility = np.std(daily_returns) * np.sqrt(252) * 100  # Annualized volatility
            sharpe_ratio = (total_return / 100) / (volatility / 100) if volatility > 0 else 0
        else:
            volatility = 0
            sharpe_ratio = 0
        
        return {
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return_pct': total_return,
            'annualized_volatility_pct': volatility,
            'sharpe_ratio': sharpe_ratio,
            'total_trades': len(self.trade_history),
            'portfolio_history_length': len(self.portfolio_history),
            'trade_history_sample': self.trade_history[:5]  # First 5 trades
        }

# Example simple momentum strategy
def simple_momentum_strategy(symbol: str, current_data: Dict, portfolio: Dict) -> Optional[str]:
    """Simple strategy: buy if price is above 5-day moving average, sell if below"""
    # This is a placeholder - in real implementation, you'd have more sophisticated logic
    # For mock data, we'll use a simple rule based on random signals
    import random
    signal = random.choice(['buy', 'sell', 'hold'])
    
    if signal == 'buy' and symbol not in portfolio['positions']:
        return 'buy'
    elif signal == 'sell' and symbol in portfolio['positions']:
        return 'sell'
    else:
        return None

if __name__ == "__main__":
    # Example usage
    engine = BacktestEngine(initial_capital=50000.0)
    
    # Test with some popular stocks
    test_symbols = ['AAPL', 'GOOGL', 'MSFT', 'BABA', 'TSLA']
    start_date = '2023-01-01'
    end_date = '2023-12-31'
    
    print("Running backtest with mock data...")
    results = engine.run_backtest(test_symbols, start_date, end_date, simple_momentum_strategy)
    
    print("\n=== BACKTEST RESULTS ===")
    for key, value in results.items():
        if key != 'trade_history_sample':
            print(f"{key}: {value}")
    
    print(f"\nSample trades: {len(results.get('trade_history_sample', []))} shown")