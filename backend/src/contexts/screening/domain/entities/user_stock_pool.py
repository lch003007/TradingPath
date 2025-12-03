"""
user_stock_pool.py - UserStockPool 實體
定義使用者自定股票池領域實體和業務邏輯
"""

from dataclasses import dataclass
from typing import List, Optional
import uuid


@dataclass
class UserStockPool:
    """
    UserStockPool 領域實體
    
    使用者自定股票池，用於選股篩選
    封裝使用者股票池的業務邏輯和狀態變更
    
    責任：
    - 管理使用者自定股票池的基本資訊
    - 驗證股票池資料的合法性
    - 提供股票池的操作方法（查詢、驗證等）
    
    注意：此實體在 ScreeningContext 中使用，與 StockPoolContext 中的 UserStockPool 
    可能有所不同，專注於選股場景的使用。
    """
    pool_id: str
    user_id: str
    name: str
    symbols: List[str]
    
    @staticmethod
    def create(
        user_id: str,
        name: str,
        symbols: List[str],
        pool_id: Optional[str] = None
    ) -> "UserStockPool":
        """
        建立新的使用者股票池實體
        
        Args:
            user_id: 使用者 ID
            name: 股票池名稱
            symbols: 股票代碼列表
            pool_id: 股票池 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 UserStockPool 實體
            
        Raises:
            ValueError: 股票池資料不合法
        """
        # 驗證使用者 ID
        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")
        
        # 驗證股票池名稱
        if not name or not name.strip():
            raise ValueError("Stock pool name cannot be empty")
        
        # 驗證股票代碼列表
        if symbols is None:
            symbols = []
        
        if not isinstance(symbols, list):
            raise ValueError("Symbols must be a list")
        
        # 過濾空字串和重複的股票代碼
        symbols = [s.strip().upper() for s in symbols if s and s.strip()]
        symbols = list(dict.fromkeys(symbols))  # 移除重複，保持順序
        
        # 生成股票池 ID（如果未提供）
        if pool_id is None:
            pool_id = str(uuid.uuid4())
        
        return UserStockPool(
            pool_id=pool_id.strip(),
            user_id=user_id.strip(),
            name=name.strip(),
            symbols=symbols
        )
    
    def contains_symbol(self, symbol: str) -> bool:
        """
        檢查股票池是否包含指定的股票代碼
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否包含該股票代碼
        """
        if not symbol or not symbol.strip():
            return False
        
        symbol = symbol.strip().upper()
        return symbol in self.symbols
    
    def get_symbol_count(self) -> int:
        """
        取得股票池中的股票數量
        
        Returns:
            股票數量
        """
        return len(self.symbols)
    
    def is_empty(self) -> bool:
        """
        檢查股票池是否為空
        
        Returns:
            是否為空
        """
        return len(self.symbols) == 0
    
    def get_symbols(self) -> List[str]:
        """
        取得股票代碼列表（副本）
        
        Returns:
            股票代碼列表的副本
        """
        return list(self.symbols)
    
    def apply_intersection(self, other_symbols: List[str]) -> List[str]:
        """
        套用交集模式：只保留同時在股票池和指定列表中的股票
        
        Args:
            other_symbols: 另一個股票代碼列表
            
        Returns:
            交集後的股票代碼列表
        """
        if not other_symbols:
            return []
        
        other_symbols_upper = [s.strip().upper() for s in other_symbols if s and s.strip()]
        return [s for s in self.symbols if s in other_symbols_upper]
    
    def apply_filter(self, other_symbols: List[str]) -> List[str]:
        """
        套用過濾模式：只保留在股票池中的指定列表股票
        
        Args:
            other_symbols: 另一個股票代碼列表
            
        Returns:
            過濾後的股票代碼列表
        """
        if not other_symbols:
            return []
        
        other_symbols_upper = [s.strip().upper() for s in other_symbols if s and s.strip()]
        return [s for s in other_symbols_upper if s in self.symbols]
    
    def apply_priority(self, other_symbols: List[str]) -> List[str]:
        """
        套用優先模式：優先使用股票池中的股票，如果股票池為空則使用指定列表
        
        Args:
            other_symbols: 另一個股票代碼列表
            
        Returns:
            優先模式後的股票代碼列表
        """
        if not self.is_empty():
            return self.get_symbols()
        
        if not other_symbols:
            return []
        
        other_symbols_upper = [s.strip().upper() for s in other_symbols if s and s.strip()]
        return list(dict.fromkeys(other_symbols_upper))  # 移除重複，保持順序


