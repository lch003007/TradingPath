"""
stock_selection_result_repository.py - StockSelectionResult Repository 介面
定義選股結果儲存庫介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime

from src.contexts.screening.domain.entities.stock_selection_result import StockSelectionResult
from src.contexts.screening.domain.entities.value_objects.selection_type import SelectionType


class StockSelectionResultRepository(ABC):
    """
    StockSelectionResultRepository 介面
    
    定義選股結果的資料存取操作
    此介面在 Domain 層定義，實作在 Infrastructure 層
    
    責任：
    - 定義選股結果的 CRUD 操作
    - 提供查詢方法（根據 ID、使用者 ID、類型等）
    - 不包含業務邏輯，只定義資料存取契約
    """
    
    @abstractmethod
    def find_by_id(self, selection_id: int) -> Optional[StockSelectionResult]:
        """
        根據選股結果 ID 查詢選股結果
        
        Args:
            selection_id: 選股結果 ID（整數）
            
        Returns:
            選股結果實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(
        self,
        user_id: int,
        limit: Optional[int] = None
    ) -> List[StockSelectionResult]:
        """
        根據使用者 ID 查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        pass
    
    @abstractmethod
    def find_by_user_id_and_type(
        self,
        user_id: int,
        selection_type: SelectionType,
        limit: Optional[int] = None
    ) -> List[StockSelectionResult]:
        """
        根據使用者 ID 和選股類型查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            selection_type: 選股結果類型
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        pass
    
    @abstractmethod
    def find_by_user_id_and_date_range(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        limit: Optional[int] = None
    ) -> List[StockSelectionResult]:
        """
        根據使用者 ID 和日期範圍查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            start_date: 開始日期
            end_date: 結束日期
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        pass
    
    @abstractmethod
    def save(self, selection_result: StockSelectionResult) -> StockSelectionResult:
        """
        儲存選股結果（新增或更新）
        
        Args:
            selection_result: 要儲存的選股結果實體
            
        Returns:
            儲存後的選股結果實體
        """
        pass
    
    @abstractmethod
    def delete(self, selection_id: int) -> bool:
        """
        刪除選股結果
        
        Args:
            selection_id: 選股結果 ID（整數）
            
        Returns:
            是否成功刪除
        """
        pass


