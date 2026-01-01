"""
position_snapshot_repository.py - PositionSnapshotRepository 介面
定義持倉快照儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional

from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot


class PositionSnapshotRepository(ABC):
    """
    PositionSnapshotRepository 介面
    
    定義持倉快照儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供持倉快照的持久化操作
    - 提供持倉快照的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, position_snapshot: PositionSnapshot) -> PositionSnapshot:
        """
        儲存持倉快照
        
        Args:
            position_snapshot: 持倉快照實體
            
        Returns:
            儲存後的持倉快照實體
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id_and_date(
        self,
        backtest_id: int,
        date: date
    ) -> List[PositionSnapshot]:
        """
        根據回測任務 ID 和日期查詢持倉快照列表
        
        Args:
            backtest_id: 回測任務 ID（整數）
            date: 日期
            
        Returns:
            持倉快照實體列表
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id_and_symbol(
        self,
        backtest_id: int,
        symbol: str
    ) -> List[PositionSnapshot]:
        """
        根據回測任務 ID 和股票代碼查詢持倉快照列表
        
        Args:
            backtest_id: 回測任務 ID（整數）
            symbol: 股票代碼
            
        Returns:
            持倉快照實體列表
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id(self, backtest_id: int) -> List[PositionSnapshot]:
        """
        根據回測任務 ID 查詢所有持倉快照
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            持倉快照實體列表
        """
        pass
    
    @abstractmethod
    def delete_by_backtest_id(self, backtest_id: int) -> bool:
        """
        刪除指定回測任務的所有持倉快照
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

