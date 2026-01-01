"""
equity_curve.py - EquityCurve ORM 模型
定義資金曲線資料表結構
"""

from sqlalchemy import Column, String, Integer, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class EquityCurve(Base):
    """
    資金曲線模型
    
    對應資料表：equity_curve
    複合主鍵：(backtest_id, date)
    """
    __tablename__ = "equity_curve"
    
    # 複合主鍵
    backtest_id = Column(Integer, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # 資金資訊
    equity = Column(Float, nullable=False)
    drawdown = Column(Float, nullable=False, default=0.0)
    
    # 定義複合主鍵
    __table_args__ = (
        PrimaryKeyConstraint('backtest_id', 'date'),
    )
    
    def __repr__(self):
        return f"<EquityCurve(backtest_id={self.backtest_id}, date={self.date}, equity={self.equity})>"

