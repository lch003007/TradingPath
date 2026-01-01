"""
strategy_conditions.py - StrategyConditions ORM 模型
定義策略條件資料表結構
"""

from sqlalchemy import Column, String, Integer
from src.core.db.connection import Base


class StrategyConditions(Base):
    """
    策略條件模型
    
    對應資料表：strategy_conditions
    主鍵：id (auto increment)
    """
    __tablename__ = "strategy_conditions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    strategy_id = Column(Integer, nullable=False)
    operator_code = Column(String, nullable=False)
    left_type = Column(String, nullable=True)
    left_value = Column(String, nullable=True)
    right_type = Column(String, nullable=True)
    right_value = Column(String, nullable=True)
    logic_node_id = Column(Integer, nullable=True)
    
    def __repr__(self):
        return f"<StrategyConditions(id={self.id}, strategy_id={self.strategy_id}, operator_code='{self.operator_code}')>"





