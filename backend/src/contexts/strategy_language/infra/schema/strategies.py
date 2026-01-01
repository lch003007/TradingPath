"""
strategies.py - Strategies ORM 模型
定義策略資料表結構
"""

from sqlalchemy import Column, String, Integer, DateTime
from src.core.db.connection import Base
from datetime import datetime


class Strategies(Base):
    """
    策略模型
    
    對應資料表：strategies
    主鍵：id (auto increment)
    """
    __tablename__ = "strategies"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    buy_condition_group_id = Column(Integer, nullable=True)
    sell_condition_group_id = Column(Integer, nullable=True)
    updated_at = Column(DateTime, nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Strategies(id={self.id}, name='{self.name}', buy_cg={self.buy_condition_group_id}, sell_cg={self.sell_condition_group_id})>"
