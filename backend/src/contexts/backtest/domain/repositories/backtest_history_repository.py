"""
backtest_history_repository.py - BacktestHistoryRepository 介面
定義回測歷史紀錄儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.backtest.domain.entities.backtest_history import BacktestHistory


class BacktestHistoryRepository(ABC):
    """
    BacktestHistoryRepository 介面
    
    定義回測歷史紀錄儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供回測歷史紀錄的持久化操作
    - 提供回測歷史紀錄的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, backtest_history: BacktestHistory) -> BacktestHistory:
        """
        儲存回測歷史紀錄
        
        Args:
            backtest_history: 回測歷史紀錄實體
            
        Returns:
            儲存後的回測歷史紀錄實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, backtest_record_id: int) -> Optional[BacktestHistory]:
        """
        根據 ID 查詢回測歷史紀錄
        
        Args:
            backtest_record_id: 回測紀錄 ID（整數）
            
        Returns:
            回測歷史紀錄實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[BacktestHistory]:
        """
        根據使用者 ID 查詢回測歷史紀錄列表
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            回測歷史紀錄實體列表（按執行時間倒序）
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[BacktestHistory]:
        """
        根據策略 ID 查詢回測歷史紀錄列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            回測歷史紀錄實體列表（按執行時間倒序）
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id(self, backtest_id: int) -> Optional[BacktestHistory]:
        """
        根據回測任務 ID 查詢回測歷史紀錄
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            回測歷史紀錄實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def delete(self, backtest_record_id: int) -> bool:
        """
        刪除回測歷史紀錄
        
        Args:
            backtest_record_id: 回測紀錄 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

