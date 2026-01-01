"""
alert_log_repository.py - AlertLog Repository 介面
定義警報日誌儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

from src.contexts.alert.domain.entities.alert_log import AlertLog


class AlertLogRepository(ABC):
    """
    AlertLog Repository 介面
    
    定義警報日誌儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供警報日誌的持久化操作
    - 提供警報日誌的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, alert_log: AlertLog) -> AlertLog:
        """
        儲存警報日誌
        
        Args:
            alert_log: 警報日誌實體
            
        Returns:
            儲存後的警報日誌實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, alert_id: int) -> Optional[AlertLog]:
        """
        根據 ID 查詢警報日誌
        
        Args:
            alert_id: 警報 ID（整數）
            
        Returns:
            警報日誌實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_monitor_config_id(
        self,
        monitor_config_id: int,
        limit: Optional[int] = None
    ) -> List[AlertLog]:
        """
        根據監督設定 ID 查詢警報日誌列表
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(
        self,
        strategy_id: int,
        limit: Optional[int] = None
    ) -> List[AlertLog]:
        """
        根據策略 ID 查詢警報日誌列表
        
        Args:
            strategy_id: 策略 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        pass
    
    @abstractmethod
    def find_by_symbol(
        self,
        symbol: str,
        limit: Optional[int] = None
    ) -> List[AlertLog]:
        """
        根據股票代碼查詢警報日誌列表
        
        Args:
            symbol: 股票代碼
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        pass
    
    @abstractmethod
    def find_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime,
        limit: Optional[int] = None
    ) -> List[AlertLog]:
        """
        根據時間範圍查詢警報日誌列表
        
        Args:
            start_time: 開始時間
            end_time: 結束時間
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        pass
    
    @abstractmethod
    def find_all(self, limit: Optional[int] = None) -> List[AlertLog]:
        """
        查詢所有警報日誌
        
        Args:
            limit: 查詢數量限制（可選）
            
        Returns:
            所有警報日誌實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, alert_id: int) -> bool:
        """
        刪除警報日誌
        
        Args:
            alert_id: 警報 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass


