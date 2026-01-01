"""
stock_repository.py - Stock Repository 介面
定義 Stock 資料存取介面
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from ..entities.stock import Stock


class StockRepository(ABC):
    """
    Stock Repository 介面
    
    定義 Stock 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, stock: Stock) -> Stock:
        """
        儲存股票
        
        Args:
            stock: 要儲存的股票實體
            
        Returns:
            儲存後的股票實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, stock_id: int) -> Optional[Stock]:
        """
        根據 ID 查詢股票
        
        Args:
            stock_id: 股票 ID
            
        Returns:
            找到的股票實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_symbol(self, symbol: str) -> Optional[Stock]:
        """
        根據股票代碼查詢股票
        
        Args:
            symbol: 股票代碼
            
        Returns:
            找到的股票實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_all(
        self,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> List[Stock]:
        """
        查詢所有股票
        
        Args:
            limit: 限制筆數
            offset: 偏移量
            is_active: 是否啟用（None 表示不篩選）
            
        Returns:
            股票實體列表
        """
        pass
    
    @abstractmethod
    def find_by_exchange(
        self,
        exchange: str,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Stock]:
        """
        根據交易所查詢股票
        
        Args:
            exchange: 交易所代碼
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            股票實體列表
        """
        pass
    
    @abstractmethod
    def find_by_exchanges(
        self,
        exchanges: List[str],
        is_active: Optional[bool] = True,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Stock]:
        """
        根據多個交易所查詢股票
        
        Args:
            exchanges: 交易所代碼列表
            is_active: 是否啟用（預設為 True，只查詢 is_active=True 的股票）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            股票實體列表
        """
        pass
    
    @abstractmethod
    def exists_by_symbol(self, symbol: str) -> bool:
        """
        檢查股票代碼是否存在
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否存在
        """
        pass
    
    @abstractmethod
    def count(self, is_active: Optional[bool] = None) -> int:
        """
        計算股票總數
        
        Args:
            is_active: 是否啟用（None 表示不篩選）
            
        Returns:
            股票總數
        """
        pass
    
    @abstractmethod
    def delete(self, stock_id: int) -> bool:
        """
        刪除股票
        
        Args:
            stock_id: 股票 ID
            
        Returns:
            是否刪除成功
        """
        pass




