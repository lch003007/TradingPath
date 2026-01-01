"""
dynamic_fields.py - DynamicFields ORM 模型
定義動態欄位資料表結構
"""

from sqlalchemy import Column, String, Integer, Date, Float, PrimaryKeyConstraint
from src.core.db.connection import Base


class DynamicFields(Base):
    """
    動態欄位模型
    
    對應資料表：dynamic_fields
    複合主鍵：(backtest_id, symbol, date, field_name)
    """
    __tablename__ = "dynamic_fields"
    
    # 複合主鍵
    backtest_id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, primary_key=True, index=True)
    date = Column(Date, primary_key=True, index=True)
    field_name = Column(String, primary_key=True, index=True)
    
    # 動態欄位資料
    value = Column(Float, nullable=False)
    
    # 明確定義複合主鍵約束
    __table_args__ = (
        PrimaryKeyConstraint('backtest_id', 'symbol', 'date', 'field_name'),
    )
    
    def __repr__(self):
        return (
            f"<DynamicFields(backtest_id={self.backtest_id}, symbol='{self.symbol}', "
            f"date={self.date}, field_name='{self.field_name}', value={self.value})>"
        )




