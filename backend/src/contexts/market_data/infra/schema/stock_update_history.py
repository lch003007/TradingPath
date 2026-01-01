"""
stock_update_history.py - StockUpdateHistory ORM 模型
定義股票更新歷史資料表結構
"""

from sqlalchemy import Column, String, DateTime
from src.core.db.connection import Base


class StockUpdateHistory(Base):
    """
    股票更新歷史模型
    
    對應資料表：stock_update_history
    主鍵：symbol
    """
    __tablename__ = "stock_update_history"
    
    # 主鍵
    symbol = Column(String, primary_key=True, index=True)
    
    # 更新時間
    updated_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<StockUpdateHistory(symbol='{self.symbol}', updated_at={self.updated_at})>"

