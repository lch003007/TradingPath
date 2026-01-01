"""
strategy_positions.py - StrategyPositions ORM 模型
定義策略持倉資料表結構
"""

from sqlalchemy import Column, String, Integer, Float, DateTime
from src.core.db.connection import Base


class StrategyPositions(Base):
    """
    策略持倉模型
    
    對應資料表：strategy_positions
    主鍵：position_id (auto increment)
    """
    __tablename__ = "strategy_positions"
    
    # 主鍵
    position_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 基本資訊
    strategy_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String, nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    avg_price = Column(Float, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<StrategyPositions(position_id={self.position_id}, strategy_id={self.strategy_id}, symbol='{self.symbol}')>"


