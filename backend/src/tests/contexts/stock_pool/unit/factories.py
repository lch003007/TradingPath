"""
factories.py - StockPool Domain 測試資料工廠
提供建立測試資料的工廠方法
"""

from datetime import datetime
from typing import List, Optional

from src.contexts.stock_pool.domain.entities.default_stock_pool import DefaultStockPool
from src.contexts.stock_pool.domain.entities.user_stock_pool import UserStockPool
from src.contexts.stock_pool.domain.entities.value_objects.stock_pool_snapshot import StockPoolSnapshot


class DefaultStockPoolFactory:
    """DefaultStockPool 測試資料工廠"""
    
    @staticmethod
    def create(
        name: str = "測試預設股票池",
        symbols: Optional[List[str]] = None,
        pool_id: Optional[str] = None
    ) -> DefaultStockPool:
        """建立測試用的 DefaultStockPool"""
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return DefaultStockPool.create(
            name=name,
            symbols=symbols,
            pool_id=pool_id
        )
    
    @staticmethod
    def create_empty(pool_id: Optional[str] = None) -> DefaultStockPool:
        """建立空的 DefaultStockPool"""
        return DefaultStockPool.create(
            name="空股票池",
            symbols=[],
            pool_id=pool_id
        )
    
    @staticmethod
    def create_with_symbols(symbols: List[str], pool_id: Optional[str] = None) -> DefaultStockPool:
        """建立包含指定股票的 DefaultStockPool"""
        return DefaultStockPool.create(
            name="自訂股票池",
            symbols=symbols,
            pool_id=pool_id
        )


class UserStockPoolFactory:
    """UserStockPool 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        name: str = "測試使用者股票池",
        symbols: Optional[List[str]] = None,
        pool_id: Optional[str] = None
    ) -> UserStockPool:
        """建立測試用的 UserStockPool"""
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return UserStockPool.create(
            user_id=user_id,
            name=name,
            symbols=symbols,
            pool_id=pool_id
        )
    
    @staticmethod
    def create_empty(user_id: str = "user-001", pool_id: Optional[str] = None) -> UserStockPool:
        """建立空的 UserStockPool"""
        return UserStockPool.create(
            user_id=user_id,
            name="空股票池",
            symbols=[],
            pool_id=pool_id
        )
    
    @staticmethod
    def create_with_symbols(
        user_id: str,
        symbols: List[str],
        pool_id: Optional[str] = None
    ) -> UserStockPool:
        """建立包含指定股票的 UserStockPool"""
        return UserStockPool.create(
            user_id=user_id,
            name="自訂股票池",
            symbols=symbols,
            pool_id=pool_id
        )


class StockPoolSnapshotFactory:
    """StockPoolSnapshot 測試資料工廠"""
    
    @staticmethod
    def create(
        pool_id: str = "pool-001",
        name: str = "測試股票池快照",
        symbols: Optional[List[str]] = None,
        fetched_at: Optional[datetime] = None
    ) -> StockPoolSnapshot:
        """建立測試用的 StockPoolSnapshot"""
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return StockPoolSnapshot.create(
            pool_id=pool_id,
            name=name,
            symbols=symbols,
            fetched_at=fetched_at
        )
    
    @staticmethod
    def create_empty(pool_id: str = "pool-001", fetched_at: Optional[datetime] = None) -> StockPoolSnapshot:
        """建立空的 StockPoolSnapshot"""
        return StockPoolSnapshot.create(
            pool_id=pool_id,
            name="空股票池快照",
            symbols=[],
            fetched_at=fetched_at
        )


