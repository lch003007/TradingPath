"""
indicator_cache.py - IndicatorCache ORM 模型
定義技術指標快取資料表結構
"""

from sqlalchemy import Column, String, Float, DateTime
from src.core.db.connection import Base


class IndicatorCache(Base):
    """
    技術指標快取模型
    
    對應資料表：indicator_cache
    主鍵：cache_key
    """
    __tablename__ = "indicator_cache"
    
    # 主鍵
    cache_key = Column(String, primary_key=True, index=True)
    
    # 快取資料
    value = Column(Float, nullable=False)
    cached_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<IndicatorCache(cache_key='{self.cache_key}', value={self.value}, cached_at={self.cached_at})>"




