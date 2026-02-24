import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from .data.simulated_data import SimulatedDataGenerator

class BacktestingEngine:
    """回测引擎"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.data_generator = SimulatedDataGenerator()
    
    def run_backtest(self, symbols: List[str], start_date: str, end_date: str) -> Dict:
        """运行回测"""
        # 获取模拟数据
        portfolio_data = {}
        for symbol in symbols:
            df = self.data_generator.get_historical_data(symbol, days=30)
            portfolio_data[symbol] = df
        
        # 简单的等权重策略
        num_stocks = len(symbols)
        position_size = self.initial_capital / num_stocks
        
        results = {}
        total_pnl = 0.0
        
        for symbol in symbols:
            df = portfolio_data[symbol]
            if len(df) < 2:
                continue
                
            # 计算简单回报
            buy_price = df['Close'].iloc[0]
            sell_price = df['Close'].iloc[-1]
            shares = position_size / buy_price
            pnl = (sell_price - buy_price) * shares
            
            results[symbol] = {
                'buy_price': buy_price,
                'sell_price': sell_price,
                'shares': shares,
                'pnl': pnl,
                'return_pct': (sell_price / buy_price - 1) * 100
            }
            total_pnl += pnl
        
        overall_return = (total_pnl / self.initial_capital) * 100
        
        return {
            'initial_capital': self.initial_capital,
            'final_value': self.initial_capital + total_pnl,
            'total_pnl': total_pnl,
            'overall_return_pct': overall_return,
            'symbol_results': results
        }