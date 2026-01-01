"""
kline_repository.py - Kline Repository 介面
定義 KlineDaily 資料存取介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import Optional, List, Dict
from ..entities.kline_daily import KlineDaily


class KlineRepository(ABC):
    """
    Kline Repository 介面
    
    定義 KlineDaily 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, kline: KlineDaily) -> KlineDaily:
        """
        儲存 K 線資料
        
        Args:
            kline: 要儲存的 K 線實體
            
        Returns:
            儲存後的 K 線實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def save_batch(self, klines: List[KlineDaily], skip_existence_check: bool = False) -> List[KlineDaily]:
        """
        批次儲存 K 線資料
        
        Args:
            klines: 要儲存的 K 線實體列表
            skip_existence_check: 是否跳過存在性檢查（用於 init 場景，已知資料不存在時可設為 True 以提升性能）
            
        Returns:
            儲存後的 K 線實體列表（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, kline_id: int) -> Optional[KlineDaily]:
        """
        根據 ID 查詢 K 線資料
        
        Args:
            kline_id: K 線 ID
            
        Returns:
            找到的 K 線實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> Optional[KlineDaily]:
        """
        根據股票代碼和日期查詢 K 線資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            找到的 K 線實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_symbol(
        self,
        symbol: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[KlineDaily]:
        """
        根據股票代碼查詢 K 線資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            K 線實體列表（按日期升序排列）
        """
        pass
    
    @abstractmethod
    def find_latest_by_symbol(
        self,
        symbol: str,
        limit: int = 1
    ) -> List[KlineDaily]:
        """
        查詢指定股票的最新 K 線資料
        
        Args:
            symbol: 股票代碼
            limit: 限制筆數（預設為 1）
            
        Returns:
            最新的 K 線實體列表（按日期降序排列）
        """
        pass
    
    @abstractmethod
    def exists_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        檢查指定股票和日期的 K 線資料是否存在
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否存在
        """
        pass
    
    @abstractmethod
    def delete_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        刪除指定股票和日期的 K 線資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否刪除成功
        """
        pass
    
    @abstractmethod
    def delete_by_symbol(
        self,
        symbol: str
    ) -> int:
        """
        刪除指定股票的所有 K 線資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            刪除的筆數
        """
        pass
    
    @abstractmethod
    def find_all_symbols_with_data(self) -> List[str]:
        """
        查詢所有已有 K 線資料的股票代碼列表
        
        Returns:
            已有 K 線資料的股票代碼列表（大寫）
        """
        pass
    
    @abstractmethod
    def find_latest_dates_by_symbols(self, symbols: List[str]) -> Dict[str, Optional[date]]:
        """
        批次查詢多個股票的最新日期
        
        Args:
            symbols: 股票代碼列表
        
        Returns:
            字典，key 為股票代碼（大寫），value 為最新日期（如果沒有資料則為 None）
        """
        pass
    
    @abstractmethod
    def find_by_symbols(
        self,
        symbols: List[str],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Dict[str, List[KlineDaily]]:
        """
        批次查詢多個股票的 K 線資料
        
        Args:
            symbols: 股票代碼列表
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            
        Returns:
            字典，key 為股票代碼（大寫），value 為該股票的 K 線實體列表（按日期升序排列）
        """
        pass




