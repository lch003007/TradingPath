"""
strategies.py - Strategies ORM 模型
定義策略資料表結構
"""

from sqlalchemy import Column, String, DateTime
from src.core.db.connection import Base


class Strategies(Base):
    """
    策略模型
    
    對應資料表：strategies
    主鍵：id
    """
    __tablename__ = "strategies"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    group_id = Column(String, nullable=True)
    root_logic_node_id = Column(String, nullable=True)
    updated_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Strategies(id='{self.id}', name='{self.name}', group_id='{self.group_id}')>"





