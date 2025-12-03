"""
strategy_groups.py - StrategyGroups ORM 模型
定義策略群組資料表結構
"""

from sqlalchemy import Column, String, Text
from src.core.db.connection import Base


class StrategyGroups(Base):
    """
    策略群組模型
    
    對應資料表：strategy_groups
    主鍵：id
    """
    __tablename__ = "strategy_groups"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<StrategyGroups(id='{self.id}', name='{self.name}')>"





