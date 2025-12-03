"""
derived_fields.py - DerivedFields ORM 模型
定義衍生欄位資料表結構
"""

from sqlalchemy import Column, String, Date, Float, DateTime, Text, PrimaryKeyConstraint
from src.core.db.connection import Base


class DerivedFields(Base):
    """
    衍生欄位模型
    
    對應資料表：derived_fields
    複合主鍵：(symbol, date, name)
    """
    __tablename__ = "derived_fields"
    
    # 複合主鍵
    symbol = Column(String, primary_key=True, index=True)
    date = Column(Date, primary_key=True, index=True)
    name = Column(String, primary_key=True, index=True)
    
    # 衍生欄位資料
    expression = Column(Text, nullable=False)
    value = Column(Float, nullable=False)
    computed_at = Column(DateTime, nullable=False)
    
    # 明確定義複合主鍵約束
    __table_args__ = (
        PrimaryKeyConstraint('symbol', 'date', 'name'),
    )
    
    def __repr__(self):
        return f"<DerivedFields(symbol='{self.symbol}', date={self.date}, name='{self.name}', value={self.value})>"




