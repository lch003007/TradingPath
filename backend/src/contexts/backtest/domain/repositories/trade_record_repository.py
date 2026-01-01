"""
trade_record_repository.py - TradeRecordRepository 介面
定義交易紀錄儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.backtest.domain.entities.trade_record import TradeRecord


class TradeRecordRepository(ABC):
    """
    TradeRecordRepository 介面
    
    定義交易紀錄儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供交易紀錄的持久化操作
    - 提供交易紀錄的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, trade_record: TradeRecord) -> TradeRecord:
        """
        儲存交易紀錄
        
        Args:
            trade_record: 交易紀錄實體
            
        Returns:
            儲存後的交易紀錄實體
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id(self, backtest_id: int) -> List[TradeRecord]:
        """
        根據回測任務 ID 查詢交易紀錄列表
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            交易紀錄實體列表
        """
        pass
    
    @abstractmethod
    def find_by_backtest_id_and_symbol(
        self,
        backtest_id: int,
        symbol: str
    ) -> List[TradeRecord]:
        """
        根據回測任務 ID 和股票代碼查詢交易紀錄列表
        
        Args:
            backtest_id: 回測任務 ID（整數）
            symbol: 股票代碼
            
        Returns:
            交易紀錄實體列表
        """
        pass
    
    @abstractmethod
    def delete_by_backtest_id(self, backtest_id: int) -> bool:
        """
        刪除指定回測任務的所有交易紀錄
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass

