"""
equity_curve_repository.py - EquityCurveRepository 介面
定義資金曲線儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.backtest.domain.entities.equity_curve_point import EquityCurvePoint


class EquityCurveRepository(ABC):
    """
    EquityCurveRepository 介面
    
    定義資金曲線儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供資金曲線點的持久化操作
    - 提供資金曲線點的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, equity_curve_point: EquityCurvePoint) -> EquityCurvePoint:
        """
        儲存資金曲線點
        
        Args:
            equity_curve_point: 資金曲線點實體
            
        Returns:
            儲存後的資金曲線點實體
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id(self, backtest_id: int) -> List[EquityCurvePoint]:
        """
        根據回測任務 ID 查詢資金曲線點列表
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            資金曲線點實體列表（按日期排序）
        """
        pass
    
    @abstractmethod
    def delete_by_backtest_id(self, backtest_id: int) -> bool:
        """
        刪除指定回測任務的所有資金曲線點
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

