"""
indicator_repository.py - Indicator Repository 介面
定義技術指標資料存取介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import date, datetime
from ..entities.technical_indicator import TechnicalIndicator


class IndicatorRepository(ABC):
    """
    Indicator Repository 介面
    
    定義 TechnicalIndicator 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, indicator: TechnicalIndicator) -> TechnicalIndicator:
        """
        儲存技術指標
        
        Args:
            indicator: 要儲存的技術指標實體
            
        Returns:
            儲存後的技術指標實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, indicator_id: int) -> Optional[TechnicalIndicator]:
        """
        根據 ID 查詢技術指標
        
        Args:
            indicator_id: 技術指標 ID
            
        Returns:
            找到的技術指標實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_name_and_params(
        self,
        name: str,
        parameters: dict,
        computed_at: datetime
    ) -> Optional[TechnicalIndicator]:
        """
        根據指標名稱、參數和計算時間查詢技術指標
        
        Args:
            name: 指標名稱
            parameters: 指標參數
            computed_at: 計算時間
            
        Returns:
            找到的技術指標實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_all(
        self,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[TechnicalIndicator]:
        """
        查詢所有技術指標
        
        Args:
            name: 指標名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            技術指標實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, indicator_id: int) -> bool:
        """
        刪除技術指標
        
        Args:
            indicator_id: 技術指標 ID
            
        Returns:
            是否刪除成功
        """
        pass




