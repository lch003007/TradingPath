"""
fundamentals.py - Fundamentals ORM 模型
定義基本面資料表結構
"""

from sqlalchemy import Column, String, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class Fundamentals(Base):
    """
    基本面模型
    
    對應資料表：fundamentals
    複合主鍵：(symbol, date)
    """
    __tablename__ = "fundamentals"
    
    # 複合主鍵
    symbol = Column(String, primary_key=True, index=True)
    date = Column(Date, primary_key=True, index=True)
    
    # 基本面資料
    eps = Column(Float, nullable=True)  # 每股盈餘
    roe = Column(Float, nullable=True)  # 股東權益報酬率
    revenue = Column(Float, nullable=True)  # 營收
    
    # 明確定義複合主鍵約束
    __table_args__ = (
        PrimaryKeyConstraint('symbol', 'date'),
    )
    
    def __repr__(self):
        return f"<Fundamentals(symbol='{self.symbol}', date={self.date}, eps={self.eps}, roe={self.roe})>"




