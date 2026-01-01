"""
backtest_result_repository.py - BacktestResultRepository 介面
定義回測結果儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import Optional

from src.contexts.backtest.domain.entities.backtest_result import BacktestResult


class BacktestResultRepository(ABC):
    """
    BacktestResultRepository 介面
    
    定義回測結果儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供回測結果的持久化操作
    - 提供回測結果的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, backtest_result: BacktestResult) -> BacktestResult:
        """
        儲存回測結果
        
        Args:
            backtest_result: 回測結果實體
            
        Returns:
            儲存後的回測結果實體
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id(self, backtest_id: int) -> Optional[BacktestResult]:
        """
        根據回測任務 ID 查詢回測結果
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            回測結果實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def delete(self, backtest_id: int) -> bool:
        """
        刪除回測結果
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

    # 可選：依指標篩選回測結果（回傳簡單列表）
    def find_by_filters(
        self,
        min_win_rate: float = None,
        max_max_drawdown: float = None,
        min_total_return: float = None,
        min_annualized_return: float = None,
        min_max_single_gain: float = None,
        max_max_single_loss: float = None,
    ) -> list:
        """
        依多條件篩選回測結果（可選指標）
        """
        raise NotImplementedError

