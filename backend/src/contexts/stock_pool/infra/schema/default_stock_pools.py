"""
default_stock_pools.py - DefaultStockPools ORM 模型
定義預設股票池資料表結構
"""

from sqlalchemy import Column, String, Text
from src.core.db.connection import Base


class DefaultStockPools(Base):
    """
    預設股票池模型
    
    對應資料表：default_stock_pools
    主鍵：pool_id
    """
    __tablename__ = "default_stock_pools"
    
    # 主鍵
    pool_id = Column(String, primary_key=True, index=True)
    
    # 基本資訊
    name = Column(String, nullable=False)
    symbols = Column(Text, nullable=False)  # JSON 格式的股票代碼列表
    
    def __repr__(self):
        return f"<DefaultStockPools(pool_id='{self.pool_id}', name='{self.name}')>"


