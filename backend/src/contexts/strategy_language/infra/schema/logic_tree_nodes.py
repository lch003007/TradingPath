"""
logic_tree_nodes.py - LogicTreeNodes ORM 模型
定義邏輯樹節點資料表結構
"""

from sqlalchemy import Column, String, JSON
from src.core.db.connection import Base


class LogicTreeNodes(Base):
    """
    邏輯樹節點模型
    
    對應資料表：logic_tree_nodes
    主鍵：id
    """
    __tablename__ = "logic_tree_nodes"
    
    id = Column(String, primary_key=True, index=True)
    parent_id = Column(String, nullable=True)
    children_ids = Column(JSON, nullable=True)  # JSON 陣列格式
    condition_id = Column(String, nullable=True)
    
    def __repr__(self):
        return f"<LogicTreeNodes(id='{self.id}', parent_id='{self.parent_id}', children_count={len(self.children_ids) if self.children_ids else 0})>"





