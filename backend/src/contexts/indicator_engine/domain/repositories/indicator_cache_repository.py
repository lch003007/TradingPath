"""
indicator_cache_repository.py - Indicator Cache Repository 介面
定義技術指標快取資料存取介面
"""

from abc import ABC, abstractmethod
from typing import Optional
from ..entities.value_objects import IndicatorCacheKey
from ..entities.technical_indicator import TechnicalIndicator


class IndicatorCacheRepository(ABC):
    """
    Indicator Cache Repository 介面
    
    定義技術指標快取的資料存取契約
    實作類別應該在 infra 層提供
    用於快取技術指標計算結果，提高計算效率
    """
    
    @abstractmethod
    def get(self, key: IndicatorCacheKey) -> Optional[TechnicalIndicator]:
        """
        從快取取得技術指標
        
        Args:
            key: 快取 key
            
        Returns:
            找到的技術指標實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def set(self, key: IndicatorCacheKey, indicator: TechnicalIndicator) -> None:
        """
        將技術指標存入快取
        
        Args:
            key: 快取 key
            indicator: 技術指標實體
        """
        pass
    
    @abstractmethod
    def delete(self, key: IndicatorCacheKey) -> bool:
        """
        從快取刪除技術指標
        
        Args:
            key: 快取 key
            
        Returns:
            是否刪除成功
        """
        pass
    
    @abstractmethod
    def exists(self, key: IndicatorCacheKey) -> bool:
        """
        檢查快取中是否存在指定 key
        
        Args:
            key: 快取 key
            
        Returns:
            是否存在
        """
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """
        清空所有快取
        
        用於快取重置或清理
        """
        pass




