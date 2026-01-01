"""
trade_records.py - TradeRecords ORM 模型
定義交易紀錄資料表結構
"""

from sqlalchemy import Column, String, Integer, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class TradeRecords(Base):
    """
    交易紀錄模型
    
    對應資料表：trade_records
    複合主鍵：(backtest_id, symbol, date, action)
    """
    __tablename__ = "trade_records"
    
    # 複合主鍵
    backtest_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    action = Column(String, nullable=False)  # BUY 或 SELL
    
    # 交易資訊
    price = Column(Float, nullable=False)
    quantity = Column(Float, nullable=False)
    fee = Column(Float, nullable=False, default=0.0)
    
    # 定義複合主鍵
    __table_args__ = (
        PrimaryKeyConstraint('backtest_id', 'symbol', 'date', 'action'),
    )
    
    def __repr__(self):
        return f"<TradeRecords(backtest_id={self.backtest_id}, symbol='{self.symbol}', date={self.date}, action='{self.action}')>"

