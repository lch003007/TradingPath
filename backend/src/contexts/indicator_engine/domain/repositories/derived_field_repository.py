"""
derived_field_repository.py - Derived Field Repository 介面
定義衍生欄位資料存取介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime
from ..entities.derived_field import DerivedField


class DerivedFieldRepository(ABC):
    """
    Derived Field Repository 介面
    
    定義 DerivedField 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, derived_field: DerivedField) -> DerivedField:
        """
        儲存衍生欄位
        
        Args:
            derived_field: 要儲存的衍生欄位實體
            
        Returns:
            儲存後的衍生欄位實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, field_id: int) -> Optional[DerivedField]:
        """
        根據 ID 查詢衍生欄位
        
        Args:
            field_id: 衍生欄位 ID
            
        Returns:
            找到的衍生欄位實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_name(
        self,
        name: str,
        computed_at: datetime
    ) -> Optional[DerivedField]:
        """
        根據欄位名稱和計算時間查詢衍生欄位
        
        Args:
            name: 欄位名稱
            computed_at: 計算時間
            
        Returns:
            找到的衍生欄位實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_all(
        self,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DerivedField]:
        """
        查詢所有衍生欄位
        
        Args:
            name: 欄位名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            衍生欄位實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, field_id: int) -> bool:
        """
        刪除衍生欄位
        
        Args:
            field_id: 衍生欄位 ID
            
        Returns:
            是否刪除成功
        """
        pass








