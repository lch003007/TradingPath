"""
default_stock_pool_repository.py - DefaultStockPool Repository 介面
定義預設股票池儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.stock_pool.domain.entities.default_stock_pool import DefaultStockPool


class DefaultStockPoolRepository(ABC):
    """
    DefaultStockPool Repository 介面
    
    定義預設股票池儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 定義預設股票池的資料存取操作
    - 提供查詢、儲存、刪除等基本 CRUD 操作
    """
    
    @abstractmethod
    def save(self, stock_pool: DefaultStockPool) -> DefaultStockPool:
        """
        儲存預設股票池
        
        Args:
            stock_pool: 預設股票池實體
            
        Returns:
            儲存後的預設股票池實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, pool_id: int) -> Optional[DefaultStockPool]:
        """
        根據 ID 查詢預設股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            預設股票池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_name(self, name: str) -> Optional[DefaultStockPool]:
        """
        根據名稱查詢預設股票池
        
        Args:
            name: 股票池名稱
            
        Returns:
            預設股票池實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[DefaultStockPool]:
        """
        查詢所有預設股票池
        
        Returns:
            所有預設股票池實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, pool_id: int) -> bool:
        """
        刪除預設股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass


