"""
backtest_repository.py - BacktestRepository 介面
定義回測任務儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.backtest.domain.entities.backtest_task import BacktestTask


class BacktestRepository(ABC):
    """
    BacktestRepository 介面
    
    定義回測任務儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供回測任務的持久化操作
    - 提供回測任務的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, backtest_task: BacktestTask) -> BacktestTask:
        """
        儲存回測任務
        
        Args:
            backtest_task: 回測任務實體
            
        Returns:
            儲存後的回測任務實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, backtest_id: int) -> Optional[BacktestTask]:
        """
        根據 ID 查詢回測任務
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            回測任務實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[BacktestTask]:
        """
        根據策略 ID 查詢回測任務列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            回測任務實體列表
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[BacktestTask]:
        """
        查詢所有回測任務
        
        Returns:
            所有回測任務實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, backtest_id: int) -> bool:
        """
        刪除回測任務
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

