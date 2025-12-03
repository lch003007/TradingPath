"""
indicator_cache_repository_impl.py - Indicator Cache Repository 實作
使用記憶體快取實作 IndicatorCacheRepository 介面
"""

from typing import Optional, Dict
from datetime import datetime

from src.contexts.indicator_engine.domain.entities.value_objects import IndicatorCacheKey
from src.contexts.indicator_engine.domain.entities.technical_indicator import TechnicalIndicator as TechnicalIndicatorEntity
from src.contexts.indicator_engine.domain.repositories.indicator_cache_repository import IndicatorCacheRepository
from src.core.logger.logger import logger


class InMemoryIndicatorCacheRepository(IndicatorCacheRepository):
    """
    Indicator Cache Repository 實作（記憶體快取）
    
    使用記憶體字典實作技術指標快取
    用於提高計算效率，避免重複計算相同的技術指標
    """
    
    def __init__(self):
        """初始化 Indicator Cache Repository"""
        self._cache: Dict[str, TechnicalIndicatorEntity] = {}
        logger.db_info("InMemoryIndicatorCacheRepository initialized")
    
    def get(self, key: IndicatorCacheKey) -> Optional[TechnicalIndicatorEntity]:
        """
        從快取取得技術指標
        
        Args:
            key: 快取 key
            
        Returns:
            找到的技術指標實體，如果不存在則回傳 None
        """
        cache_key_str = key.to_string()
        
        if cache_key_str in self._cache:
            logger.db_info(f"Cache hit key={cache_key_str}")
            return self._cache[cache_key_str]
        else:
            logger.db_info(f"Cache miss key={cache_key_str}")
            return None
    
    def set(self, key: IndicatorCacheKey, indicator: TechnicalIndicatorEntity) -> None:
        """
        將技術指標存入快取
        
        Args:
            key: 快取 key
            indicator: 技術指標實體
        """
        cache_key_str = key.to_string()
        self._cache[cache_key_str] = indicator
        logger.db_info(f"Cache set key={cache_key_str} indicator_name={indicator.name}")
    
    def delete(self, key: IndicatorCacheKey) -> bool:
        """
        從快取刪除技術指標
        
        Args:
            key: 快取 key
            
        Returns:
            是否刪除成功
        """
        cache_key_str = key.to_string()
        
        if cache_key_str in self._cache:
            del self._cache[cache_key_str]
            logger.db_info(f"Cache delete success key={cache_key_str}")
            return True
        else:
            logger.db_info(f"Cache delete failed key={cache_key_str} result=not_found")
            return False
    
    def exists(self, key: IndicatorCacheKey) -> bool:
        """
        檢查快取中是否存在指定 key
        
        Args:
            key: 快取 key
            
        Returns:
            是否存在
        """
        cache_key_str = key.to_string()
        exists = cache_key_str in self._cache
        logger.db_info(f"Cache exists check key={cache_key_str} result={exists}")
        return exists
    
    def clear(self) -> None:
        """
        清空所有快取
        
        用於快取重置或清理
        """
        count = len(self._cache)
        self._cache.clear()
        logger.db_info(f"Cache clear count={count}")




