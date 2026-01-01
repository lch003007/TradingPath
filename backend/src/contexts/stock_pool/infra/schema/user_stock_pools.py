"""
user_stock_pools.py - UserStockPools ORM 模型
定義使用者股票池資料表結構
"""

from sqlalchemy import Column, String, Integer, Text, DateTime
from src.core.db.connection import Base


class UserStockPools(Base):
    """
    使用者股票池模型
    
    對應資料表：user_stock_pools
    主鍵：pool_id (auto increment)
    """
    __tablename__ = "user_stock_pools"
    __table_args__ = {"extend_existing": True}
    
    # 主鍵
    pool_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 基本資訊
    user_id = Column(Integer, nullable=False, index=True)
    name = Column(String, nullable=False)
    symbols = Column(Text, nullable=False)  # JSON 格式的股票代碼列表
    updated_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<UserStockPools(pool_id={self.pool_id}, user_id={self.user_id}, name='{self.name}')>"


