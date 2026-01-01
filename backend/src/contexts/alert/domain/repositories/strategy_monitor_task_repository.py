"""
strategy_monitor_task_repository.py - StrategyMonitorTask Repository 介面
定義策略監督任務儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.alert.domain.entities.strategy_monitor_task import StrategyMonitorTask


class StrategyMonitorTaskRepository(ABC):
    """
    StrategyMonitorTask Repository 介面
    
    定義策略監督任務儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供策略監督任務的持久化操作
    - 提供策略監督任務的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, task: StrategyMonitorTask) -> StrategyMonitorTask:
        """
        儲存策略監督任務
        
        Args:
            task: 策略監督任務實體
            
        Returns:
            儲存後的策略監督任務實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, task_id: int) -> Optional[StrategyMonitorTask]:
        """
        根據 ID 查詢策略監督任務
        
        Args:
            task_id: 任務 ID（整數）
            
        Returns:
            策略監督任務實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_monitor_config_id(self, monitor_config_id: int) -> Optional[StrategyMonitorTask]:
        """
        根據監督設定 ID 查詢策略監督任務
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            策略監督任務實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[StrategyMonitorTask]:
        """
        查詢所有策略監督任務
        
        Returns:
            所有策略監督任務實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, task_id: int) -> bool:
        """
        刪除策略監督任務
        
        Args:
            task_id: 任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass


