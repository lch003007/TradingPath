"""
fundamental_repository.py - Fundamental Repository 介面
定義 FundamentalRecord 資料存取介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import Optional, List
from ..entities.fundamental_record import FundamentalRecord


class FundamentalRepository(ABC):
    """
    Fundamental Repository 介面
    
    定義 FundamentalRecord 實體的資料存取契約
    實作類別應該在 infra 層提供
    """
    
    @abstractmethod
    def save(self, fundamental: FundamentalRecord) -> FundamentalRecord:
        """
        儲存基本面資料
        
        Args:
            fundamental: 要儲存的基本面實體
            
        Returns:
            儲存後的基本面實體（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def save_batch(self, fundamentals: List[FundamentalRecord]) -> List[FundamentalRecord]:
        """
        批次儲存基本面資料
        
        Args:
            fundamentals: 要儲存的基本面實體列表
            
        Returns:
            儲存後的基本面實體列表（包含生成的 ID）
        """
        pass
    
    @abstractmethod
    def find_by_id(self, fundamental_id: int) -> Optional[FundamentalRecord]:
        """
        根據 ID 查詢基本面資料
        
        Args:
            fundamental_id: 基本面 ID
            
        Returns:
            找到的基本面實體，如果不存在則回傳 None
        """
        pass
    
    @abstractmethod
    def find_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> Optional[FundamentalRecord]:
        """
        根據股票代碼和日期查詢基本面資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            找到的基本面實體，如果不存在則回傳 None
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
    ) -> List[FundamentalRecord]:
        """
        根據股票代碼查詢基本面資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            基本面實體列表（按日期升序排列）
        """
        pass
    
    @abstractmethod
    def find_latest_by_symbol(
        self,
        symbol: str,
        limit: int = 1
    ) -> List[FundamentalRecord]:
        """
        查詢指定股票的最新基本面資料
        
        Args:
            symbol: 股票代碼
            limit: 限制筆數（預設為 1）
            
        Returns:
            最新的基本面實體列表（按日期降序排列）
        """
        pass
    
    @abstractmethod
    def exists_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        檢查指定股票和日期的基本面資料是否存在
        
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
        刪除指定股票和日期的基本面資料
        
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
        刪除指定股票的所有基本面資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            刪除的筆數
        """
        pass




