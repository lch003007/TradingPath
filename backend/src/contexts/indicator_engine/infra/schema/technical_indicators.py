"""
technical_indicators.py - TechnicalIndicators ORM 模型
定義技術指標資料表結構
"""

from sqlalchemy import Column, String, Date, Float, DateTime, Text, PrimaryKeyConstraint
from src.core.db.connection import Base


class TechnicalIndicators(Base):
    """
    技術指標模型
    
    對應資料表：technical_indicators
    複合主鍵：(symbol, date, name)
    """
    __tablename__ = "technical_indicators"
    
    # 複合主鍵
    symbol = Column(String, primary_key=True, index=True)
    date = Column(Date, primary_key=True, index=True)
    name = Column(String, primary_key=True, index=True)
    
    # 技術指標資料
    parameters = Column(Text, nullable=False)  # JSON 字串格式的參數字典
    value = Column(Float, nullable=False)
    computed_at = Column(DateTime, nullable=False)
    
    # 明確定義複合主鍵約束
    __table_args__ = (
        PrimaryKeyConstraint('symbol', 'date', 'name'),
    )
    
    def __repr__(self):
        return f"<TechnicalIndicators(symbol='{self.symbol}', date={self.date}, name='{self.name}', value={self.value})>"




