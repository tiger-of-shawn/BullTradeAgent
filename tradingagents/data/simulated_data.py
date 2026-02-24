import random
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class SimulatedDataGenerator:
    """生成高质量的模拟股票数据，用于开发和测试"""
    
    def __init__(self):
        self.stocks = {
            'BABA': {'name': '阿里巴巴', 'base_price': 85.0, 'volatility': 0.03},
            'AAPL': {'name': '苹果', 'base_price': 175.0, 'volatility': 0.02},
            'GOOGL': {'name': '谷歌', 'base_price': 140.0, 'volatility': 0.025},
            'MSFT': {'name': '微软', 'base_price': 330.0, 'volatility': 0.018},
            'TSLA': {'name': '特斯拉', 'base_price': 250.0, 'volatility': 0.04}
        }
    
    def generate_historical_data(self, symbol, days=30):
        """生成历史价格数据"""
        if symbol not in self.stocks:
            raise ValueError(f"Unknown symbol: {symbol}")
            
        stock_info = self.stocks[symbol]
        base_price = stock_info['base_price']
        volatility = stock_info['volatility']
        
        # 生成日期范围
        end_date = datetime.now()
        dates = [end_date - timedelta(days=i) for i in range(days)]
        dates.reverse()
        
        # 生成价格序列（使用几何布朗运动）
        prices = [base_price]
        for i in range(1, days):
            # 随机波动
            change = random.gauss(0, volatility)
            new_price = prices[-1] * (1 + change)
            prices.append(max(new_price, 0.01))  # 确保价格为正
        
        # 生成OHLCV数据
        data = []
        for i, date in enumerate(dates):
            close_price = prices[i]
            # 开盘价基于前一天收盘价
            open_price = prices[i-1] if i > 0 else close_price
            # 高低价在开盘收盘之间随机波动
            high_price = max(open_price, close_price) * (1 + random.uniform(0, 0.02))
            low_price = min(open_price, close_price) * (1 - random.uniform(0, 0.02))
            # 成交量
            volume = random.randint(1000000, 10000000)
            
            data.append({
                'Date': date,
                'Open': open_price,
                'High': high_price,
                'Low': low_price,
                'Close': close_price,
                'Volume': volume
            })
        
        df = pd.DataFrame(data)
        df.set_index('Date', inplace=True)
        return df
    
    def get_stock_info(self, symbol):
        """获取股票基本信息"""
        if symbol not in self.stocks:
            raise ValueError(f"Unknown symbol: {symbol}")
            
        stock_info = self.stocks[symbol]
        base_price = stock_info['base_price']
        
        return {
            'symbol': symbol,
            'companyName': stock_info['name'],
            'marketCap': base_price * 1000000000,  # 假设10亿股
            'trailingPE': round(random.uniform(15, 30), 2),
            'trailingEps': round(base_price / random.uniform(15, 30), 2),
            'dividendYield': round(random.uniform(0, 0.03), 4),
            'fiftyTwoWeekHigh': round(base_price * 1.3, 2),
            'fiftyTwoWeekLow': round(base_price * 0.7, 2),
            'sector': 'Technology',
            'industry': 'Internet Services'
        }

# 全局实例
simulator = SimulatedDataGenerator()

def get_stock_data(symbol):
    """统一的数据获取接口"""
    hist_data = simulator.generate_historical_data(symbol, days=5)
    info_data = simulator.get_stock_info(symbol)
    return hist_data, info_data