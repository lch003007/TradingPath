"""
dynamic_field_repository.py - Dynamic Field Repository 介面
定義動態欄位資料存取介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import date
from ..entities.dynamic_field import DynamicField


class DynamicFieldRepository(ABC):
    """
    Dynamic Field Repository 介面
    
    定義 DynamicField 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, dynamic_field: DynamicField) -> DynamicField:
        """
        儲存動態欄位
        
        Args:
            dynamic_field: 要儲存的動態欄位實體
            
        Returns:
            儲存後的動態欄位實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, field_id: int) -> Optional[DynamicField]:
        """
        根據 ID 查詢動態欄位
        
        Args:
            field_id: 動態欄位 ID
            
        Returns:
            找到的動態欄位實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_backtest_and_symbol_and_date(
        self,
        backtest_id: int,
        symbol: str,
        date: date,
        field_name: Optional[str] = None
    ) -> List[DynamicField]:
        """
        根據回測 ID、股票代碼、日期和欄位名稱查詢動態欄位
        
        Args:
            backtest_id: 回測 ID（整數）
            symbol: 股票代碼
            date: 日期
            field_name: 欄位名稱（可選，用於篩選）
            
        Returns:
            動態欄位實體列表
        """
        pass
    
    @abstractmethod
    def find_by_backtest(
        self,
        backtest_id: int,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DynamicField]:
        """
        根據回測 ID 查詢所有動態欄位
        
        Args:
            backtest_id: 回測 ID（整數）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            動態欄位實體列表
        """
        pass
    
    @abstractmethod
    def find_all(
        self,
        backtest_id: Optional[int] = None,
        symbol: Optional[str] = None,
        field_name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DynamicField]:
        """
        查詢所有動態欄位
        
        Args:
            backtest_id: 回測 ID（可選，整數，用於篩選）
            symbol: 股票代碼（可選，用於篩選）
            field_name: 欄位名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            動態欄位實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, field_id: int) -> bool:
        """
        刪除動態欄位
        
        Args:
            field_id: 動態欄位 ID
            
        Returns:
            是否刪除成功
        """
        pass
    
    @abstractmethod
    def delete_by_backtest(self, backtest_id: int) -> int:
        """
        根據回測 ID 刪除所有動態欄位
        
        Args:
            backtest_id: 回測 ID（整數）
            
        Returns:
            刪除的筆數
        """
        pass








