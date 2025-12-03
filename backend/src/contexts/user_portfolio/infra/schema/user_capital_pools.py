"""
user_capital_pools.py - UserCapitalPools ORM 模型
定義使用者資金池資料表結構
"""

from sqlalchemy import Column, String, Float, DateTime
from src.core.db.connection import Base


class UserCapitalPools(Base):
    """
    使用者資金池模型
    
    對應資料表：user_capital_pools
    主鍵：pool_id
    """
    __tablename__ = "user_capital_pools"
    
    # 主鍵
    pool_id = Column(String, primary_key=True, index=True)
    
    # 基本資訊
    user_id = Column(String, nullable=False, index=True)
    total_capital = Column(Float, nullable=False)
    available_capital = Column(Float, nullable=False)
    used_capital = Column(Float, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<UserCapitalPools(pool_id='{self.pool_id}', user_id='{self.user_id}', total_capital={self.total_capital})>"


