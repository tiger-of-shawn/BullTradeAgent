#!/usr/bin/env python3
"""
Trading Strategy Framework
Combines MACD, RSI, and Bollinger Bands for comprehensive trading signals
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingStrategy:
    """Comprehensive trading strategy combining multiple technical indicators."""
    
    def __init__(self, 
                 rsi_overbought: float = 70.0,
                 rsi_oversold: float = 30.0,
                 macd_signal_threshold: float = 0.0,
                 bb_std_multiplier: float = 2.0):
        """
        Initialize trading strategy with configurable parameters.
        
        Args:
            rsi_overbought: RSI level above which asset is considered overbought
            rsi_oversold: RSI level below which asset is considered oversold  
            macd_signal_threshold: Threshold for MACD signal line crossovers
            bb_std_multiplier: Standard deviation multiplier for Bollinger Bands
        """
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        self.macd_signal_threshold = macd_signal_threshold
        self.bb_std_multiplier = bb_std_multiplier
        
    def calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI indicator."""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)  # Fill initial NaN values with neutral 50
    
    def calculate_macd(self, prices: pd.Series, 
                      fast_period: int = 12, 
                      slow_period: int = 26, 
                      signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate MACD indicator."""
        exp1 = prices.ewm(span=fast_period).mean()
        exp2 = prices.ewm(span=slow_period).mean()
        macd_line = exp1 - exp2
        signal_line = macd_line.ewm(span=signal_period).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    def calculate_bollinger_bands(self, prices: pd.Series, 
                                 window: int = 20, 
                                 std_multiplier: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands."""
        rolling_mean = prices.rolling(window=window).mean()
        rolling_std = prices.rolling(window=window).std()
        upper_band = rolling_mean + (rolling_std * std_multiplier)
        lower_band = rolling_mean - (rolling_std * std_multiplier)
        return upper_band, rolling_mean, lower_band
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate comprehensive trading signals based on multiple indicators.
        
        Args:
            data: DataFrame with 'Close' column containing price data
            
        Returns:
            DataFrame with additional signal columns
        """
        df = data.copy()
        close_prices = df['Close']
        
        # Calculate all indicators
        df['RSI'] = self.calculate_rsi(close_prices)
        macd_line, signal_line, histogram = self.calculate_macd(close_prices)
        df['MACD_Line'] = macd_line
        df['MACD_Signal'] = signal_line
        df['MACD_Histogram'] = histogram
        
        upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands(
            close_prices, std_multiplier=self.bb_std_multiplier
        )
        df['BB_Upper'] = upper_bb
        df['BB_Middle'] = middle_bb
        df['BB_Lower'] = lower_bb
        df['BB_Position'] = (close_prices - lower_bb) / (upper_bb - lower_bb)
        
        # Generate individual signals
        df['RSI_Signal'] = self._generate_rsi_signal(df['RSI'])
        df['MACD_Signal_Binary'] = self._generate_macd_signal(df['MACD_Line'], df['MACD_Signal'])
        df['BB_Signal'] = self._generate_bb_signal(close_prices, df['BB_Upper'], df['BB_Lower'])
        
        # Generate combined signal
        df['Combined_Signal'] = self._combine_signals(
            df['RSI_Signal'], 
            df['MACD_Signal_Binary'], 
            df['BB_Signal']
        )
        
        # Add confidence score
        df['Confidence_Score'] = self._calculate_confidence(
            df['RSI_Signal'], 
            df['MACD_Signal_Binary'], 
            df['BB_Signal']
        )
        
        return df
    
    def _generate_rsi_signal(self, rsi: pd.Series) -> pd.Series:
        """Generate RSI-based signals."""
        signal = pd.Series(0, index=rsi.index)
        signal[rsi < self.rsi_oversold] = 1   # Buy signal (oversold)
        signal[rsi > self.rsi_overbought] = -1  # Sell signal (overbought)
        return signal
    
    def _generate_macd_signal(self, macd_line: pd.Series, signal_line: pd.Series) -> pd.Series:
        """Generate MACD-based signals."""
        signal = pd.Series(0, index=macd_line.index)
        # Bullish crossover: MACD crosses above signal line
        signal[(macd_line > signal_line) & (macd_line.shift(1) <= signal_line.shift(1))] = 1
        # Bearish crossover: MACD crosses below signal line  
        signal[(macd_line < signal_line) & (macd_line.shift(1) >= signal_line.shift(1))] = -1
        return signal
    
    def _generate_bb_signal(self, price: pd.Series, upper_bb: pd.Series, lower_bb: pd.Series) -> pd.Series:
        """Generate Bollinger Bands-based signals."""
        signal = pd.Series(0, index=price.index)
        # Price near lower band suggests buying opportunity
        signal[price <= lower_bb] = 1
        # Price near upper band suggests selling opportunity
        signal[price >= upper_bb] = -1
        return signal
    
    def _combine_signals(self, rsi_sig: pd.Series, macd_sig: pd.Series, bb_sig: pd.Series) -> pd.Series:
        """Combine multiple signals into a single decision."""
        # Simple majority voting
        combined = rsi_sig + macd_sig + bb_sig
        final_signal = pd.Series(0, index=combined.index)
        final_signal[combined >= 2] = 1    # Strong buy
        final_signal[combined <= -2] = -1  # Strong sell
        final_signal[(combined == 1) | (combined == -1)] = 0  # Weak signals = hold
        return final_signal
    
    def _calculate_confidence(self, rsi_sig: pd.Series, macd_sig: pd.Series, bb_sig: pd.Series) -> pd.Series:
        """Calculate confidence score based on signal agreement."""
        # Count how many indicators agree
        agreement = (rsi_sig != 0).astype(int) + (macd_sig != 0).astype(int) + (bb_sig != 0).astype(int)
        # Weight by strength of agreement
        confidence = agreement / 3.0  # Normalize to 0-1 range
        return confidence
    
    def backtest_strategy(self, data: pd.DataFrame, initial_capital: float = 10000.0) -> Dict:
        """
        Backtest the trading strategy.
        
        Args:
            data: Historical price data with signals
            initial_capital: Starting capital for backtest
            
        Returns:
            Dictionary with backtest results
        """
        df = data.copy()
        position = 0  # 0 = no position, 1 = long position
        capital = initial_capital
        shares = 0
        trades = []
        portfolio_values = []
        
        for i in range(len(df)):
            current_price = df['Close'].iloc[i]
            signal = df['Combined_Signal'].iloc[i]
            confidence = df['Confidence_Score'].iloc[i]
            
            # Execute trades based on signals
            if signal == 1 and position == 0:  # Buy signal
                shares_to_buy = capital / current_price
                shares += shares_to_buy
                capital = 0
                position = 1
                trades.append({
                    'date': df.index[i],
                    'action': 'BUY',
                    'price': current_price,
                    'shares': shares_to_buy,
                    'confidence': confidence
                })
                logger.info(f"BUY at {current_price:.2f} (Confidence: {confidence:.2f})")
                
            elif signal == -1 and position == 1:  # Sell signal
                capital = shares * current_price
                shares = 0
                position = 0
                trades.append({
                    'date': df.index[i],
                    'action': 'SELL',
                    'price': current_price,
                    'shares': shares,
                    'confidence': confidence
                })
                logger.info(f"SELL at {current_price:.2f} (Confidence: {confidence:.2f})")
            
            # Calculate portfolio value
            portfolio_value = capital + (shares * current_price)
            portfolio_values.append(portfolio_value)
        
        # Final portfolio value
        final_value = portfolio_values[-1] if portfolio_values else initial_capital
        total_return = (final_value - initial_capital) / initial_capital * 100
        
        return {
            'initial_capital': initial_capital,
            'final_value': final_value,
            'total_return_pct': total_return,
            'number_of_trades': len(trades),
            'trades': trades,
            'portfolio_values': portfolio_values
        }

def create_mock_stock_data(days: int = 100, start_price: float = 100.0) -> pd.DataFrame:
    """Create mock stock data for testing."""
    np.random.seed(42)
    dates = pd.date_range(start='2024-01-01', periods=days, freq='D')
    
    # Generate realistic price movements with some trend and volatility
    returns = np.random.normal(0.001, 0.02, days)  # Small positive drift, 2% daily volatility
    prices = [start_price]
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    df = pd.DataFrame({
        'Open': prices,
        'High': [p * (1 + np.random.uniform(0, 0.03)) for p in prices],
        'Low': [p * (1 - np.random.uniform(0, 0.03)) for p in prices],
        'Close': prices,
        'Volume': np.random.randint(1000000, 10000000, days)
    }, index=dates)
    
    return df

if __name__ == "__main__":
    # Test the strategy with mock data
    print("🚀 Testing Trading Strategy Framework")
    print("=" * 50)
    
    # Create mock data
    mock_data = create_mock_stock_data(days=200, start_price=80.0)
    print(f"✅ Created mock data: {mock_data.shape}")
    print(f"   Date range: {mock_data.index[0]} to {mock_data.index[-1]}")
    print(f"   Price range: ${mock_data['Close'].min():.2f} - ${mock_data['Close'].max():.2f}")
    
    # Initialize strategy
    strategy = TradingStrategy()
    print(f"\n🎯 Strategy Parameters:")
    print(f"   RSI Overbought: {strategy.rsi_overbought}")
    print(f"   RSI Oversold: {strategy.rsi_oversold}")
    print(f"   BB Std Multiplier: {strategy.bb_std_multiplier}")
    
    # Generate signals
    print(f"\n📊 Generating trading signals...")
    signal_data = strategy.generate_signals(mock_data)
    
    # Show recent signals
    recent_signals = signal_data.tail(10)
    print(f"\n📈 Recent Signals (last 10 days):")
    for idx, row in recent_signals.iterrows():
        if row['Combined_Signal'] != 0:
            action = "BUY" if row['Combined_Signal'] == 1 else "SELL"
            print(f"   {idx.date()}: {action} (Confidence: {row['Confidence_Score']:.2f})")
    
    # Backtest
    print(f"\n🧪 Running backtest...")
    backtest_results = strategy.backtest_strategy(signal_data)
    
    print(f"\n📊 Backtest Results:")
    print(f"   Initial Capital: ${backtest_results['initial_capital']:,.2f}")
    print(f"   Final Value: ${backtest_results['final_value']:,.2f}")
    print(f"   Total Return: {backtest_results['total_return_pct']:.2f}%")
    print(f"   Number of Trades: {backtest_results['number_of_trades']}")
    
    print(f"\n✅ Trading Strategy Framework ready!")