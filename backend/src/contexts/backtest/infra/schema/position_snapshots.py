"""
position_snapshots.py - PositionSnapshots ORM 模型
定義持倉快照資料表結構
"""

from sqlalchemy import Column, String, Integer, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class PositionSnapshots(Base):
    """
    持倉快照模型
    
    對應資料表：position_snapshots
    複合主鍵：(backtest_id, symbol, date)
    """
    __tablename__ = "position_snapshots"
    
    # 複合主鍵
    backtest_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # 持倉資訊
    quantity = Column(Float, nullable=False)
    avg_price = Column(Float, nullable=False)
    value = Column(Float, nullable=False)
    
    # 定義複合主鍵
    __table_args__ = (
        PrimaryKeyConstraint('backtest_id', 'symbol', 'date'),
    )
    
    def __repr__(self):
        return f"<PositionSnapshots(backtest_id={self.backtest_id}, symbol='{self.symbol}', date={self.date}, quantity={self.quantity})>"

