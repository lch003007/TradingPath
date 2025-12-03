"""
kline_daily.py - KlineDaily ORM 模型
定義每日 K 線資料表結構
"""

from sqlalchemy import Column, String, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class KlineDaily(Base):
    """
    每日 K 線模型
    
    對應資料表：kline_daily
    複合主鍵：(symbol, date)
    """
    __tablename__ = "kline_daily"
    
    # 複合主鍵
    symbol = Column(String, primary_key=True, index=True)
    date = Column(Date, primary_key=True, index=True)
    
    # K 線資料
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    
    # 明確定義複合主鍵約束
    __table_args__ = (
        PrimaryKeyConstraint('symbol', 'date'),
    )
    
    def __repr__(self):
        return f"<KlineDaily(symbol='{self.symbol}', date={self.date}, close={self.close})>"




