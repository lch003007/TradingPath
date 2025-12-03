"""
stocks.py - Stocks ORM 模型
定義股票資料表結構
"""

from sqlalchemy import Column, String, Date, Boolean
from src.core.db.connection import Base


class Stocks(Base):
    """
    股票模型
    
    對應資料表：stocks
    主鍵：symbol
    """
    __tablename__ = "stocks"
    
    # 主鍵
    symbol = Column(String, primary_key=True, index=True)
    
    # 基本資訊
    name = Column(String, nullable=False)
    listed_date = Column(Date, nullable=False)
    exchange = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    def __repr__(self):
        return f"<Stocks(symbol='{self.symbol}', name='{self.name}', exchange='{self.exchange}')>"




