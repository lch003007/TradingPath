"""
logic_tree_nodes.py - LogicTreeNodes ORM 模型
定義邏輯樹節點資料表結構
"""

from sqlalchemy import Column, String, Integer, JSON
from src.core.db.connection import Base


class LogicTreeNodes(Base):
    """
    邏輯樹節點模型
    
    對應資料表：logic_tree_nodes
    主鍵：id (auto increment)
    """
    __tablename__ = "logic_tree_nodes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    parent_id = Column(Integer, nullable=True)
    children_ids = Column(JSON, nullable=True)  # JSON 陣列格式（存儲 Integer 列表）
    condition_id = Column(Integer, nullable=True)
    aggregation = Column(String, nullable=True, default="AND")  # 子節點聚合方式：AND / OR
    
    def __repr__(self):
        return (
            f"<LogicTreeNodes(id={self.id}, parent_id={self.parent_id}, "
            f"children_count={len(self.children_ids) if self.children_ids else 0}, "
            f"aggregation={self.aggregation})>"
        )





