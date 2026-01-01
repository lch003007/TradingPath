"""
stock_update_history_repository.py - StockUpdateHistory Repository 介面
定義 StockUpdateHistory 資料存取介面
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, List, Dict
from ..entities.stock_update_history import StockUpdateHistory


class StockUpdateHistoryRepository(ABC):
    """
    StockUpdateHistory Repository 介面
    
    定義 StockUpdateHistory 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, history: StockUpdateHistory) -> StockUpdateHistory:
        """
        儲存或更新股票更新歷史
        
        Args:
            history: 要儲存的股票更新歷史實體
            
        Returns:
            儲存後的股票更新歷史實體
        """
        pass
    
    @abstractmethod
    def find_by_symbol(self, symbol: str) -> Optional[StockUpdateHistory]:
        """
        根據股票代碼查詢股票更新歷史
        
        Args:
            symbol: 股票代碼
            
        Returns:
            找到的股票更新歷史實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def update_or_create(self, symbol: str, updated_at: datetime = None) -> StockUpdateHistory:
        """
        更新或創建股票更新歷史
        
        如果該 symbol 存在，則更新 updated_at
        如果不存在，則創建新記錄
        
        Args:
            symbol: 股票代碼
            updated_at: 更新時間（如果為 None 則使用當前時間）
            
        Returns:
            更新或創建後的股票更新歷史實體
        """
        pass
    
    @abstractmethod
    def is_updated_today(self, symbol: str) -> bool:
        """
        檢查指定股票是否在今天更新過
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否在今天更新過（如果記錄不存在則返回 False）
        """
        pass
    
    @abstractmethod
    def find_by_symbols(self, symbols: List[str]) -> Dict[str, Optional[StockUpdateHistory]]:
        """
        批次查詢多個股票的更新歷史
        
        Args:
            symbols: 股票代碼列表
            
        Returns:
            字典，key 為股票代碼（大寫），value 為股票更新歷史實體（如果不存在則為 None）
        """
        pass

