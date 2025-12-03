"""
factories.py - 測試工廠類別
使用 factory_boy 建立測試資料
"""

import factory
from datetime import date, datetime
from src.contexts.market_data.domain.entities.stock import Stock
from src.contexts.market_data.domain.entities.kline_daily import KlineDaily
from src.contexts.market_data.domain.entities.fundamental_record import FundamentalRecord
from src.contexts.market_data.domain.entities.value_objects import MarketStockSnapshot


class StockFactory(factory.Factory):
    """Stock 實體工廠"""
    class Meta:
        model = Stock
    
    id = factory.Sequence(lambda n: n)
    symbol = factory.Sequence(lambda n: f"STOCK{n:04d}")
    name = factory.Faker('company')
    listed_date = factory.LazyFunction(lambda: date(2020, 1, 1))
    exchange = "NYSE"
    is_active = True
    
    @classmethod
    def create_inactive(cls, **kwargs):
        """建立停用股票"""
        return cls(is_active=False, **kwargs)
    
    @classmethod
    def create_with_symbol(cls, symbol: str, **kwargs):
        """建立指定代碼的股票"""
        return cls(symbol=symbol, **kwargs)


class KlineDailyFactory(factory.Factory):
    """KlineDaily 實體工廠"""
    class Meta:
        model = KlineDaily
    
    id = factory.Sequence(lambda n: n)
    symbol = factory.Sequence(lambda n: f"STOCK{n:04d}")
    date = factory.LazyFunction(lambda: date.today())
    open = factory.Faker('pyfloat', positive=True, min_value=10, max_value=1000)
    high = factory.LazyAttribute(lambda obj: obj.open * 1.1)
    low = factory.LazyAttribute(lambda obj: obj.open * 0.9)
    close = factory.LazyAttribute(lambda obj: obj.open * 1.05)
    volume = factory.Faker('pyfloat', positive=True, min_value=1000, max_value=1000000)
    
    @classmethod
    def create_positive(cls, **kwargs):
        """建立上漲的 K 線（收盤價 > 開盤價）"""
        open_price = kwargs.get('open', 100.0)
        return cls(
            open=open_price,
            high=open_price * 1.1,
            low=open_price * 0.9,
            close=open_price * 1.05,
            **{k: v for k, v in kwargs.items() if k not in ['open', 'high', 'low', 'close']}
        )
    
    @classmethod
    def create_negative(cls, **kwargs):
        """建立下跌的 K 線（收盤價 < 開盤價）"""
        open_price = kwargs.get('open', 100.0)
        return cls(
            open=open_price,
            high=open_price * 1.05,
            low=open_price * 0.9,
            close=open_price * 0.95,
            **{k: v for k, v in kwargs.items() if k not in ['open', 'high', 'low', 'close']}
        )


class FundamentalRecordFactory(factory.Factory):
    """FundamentalRecord 實體工廠"""
    class Meta:
        model = FundamentalRecord
    
    id = factory.Sequence(lambda n: n)
    symbol = factory.Sequence(lambda n: f"STOCK{n:04d}")
    date = factory.LazyFunction(lambda: date.today())
    eps = factory.Faker('pyfloat', min_value=-10, max_value=50)
    roe = factory.Faker('pyfloat', min_value=-50, max_value=100)
    revenue = factory.Faker('pyfloat', positive=True, min_value=1000000, max_value=1000000000)
    
    @classmethod
    def create_profitable(cls, **kwargs):
        """建立獲利的基本面資料"""
        return cls(eps=10.0, roe=15.0, revenue=100000000, **kwargs)
    
    @classmethod
    def create_loss_making(cls, **kwargs):
        """建立虧損的基本面資料"""
        return cls(eps=-5.0, roe=-10.0, revenue=50000000, **kwargs)


class MarketStockSnapshotFactory(factory.Factory):
    """MarketStockSnapshot 值物件工廠"""
    class Meta:
        model = MarketStockSnapshot
    
    symbols = factory.LazyFunction(lambda: ["AAPL", "GOOGL", "MSFT"])
    timestamp = factory.LazyFunction(datetime.utcnow)
    
    @classmethod
    def create_with_symbols(cls, symbols: list, **kwargs):
        """建立指定股票代碼的快照"""
        return cls(symbols=symbols, **kwargs)




