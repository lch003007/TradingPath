"""
user_stock_pool.py - UserStockPool 實體
定義使用者自訂股票池領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class UserStockPool:
    """
    UserStockPool 領域實體
    
    使用者自訂股票池，可供回測與選股使用
    封裝使用者股票池的業務邏輯和狀態變更
    
    責任：
    - 管理使用者自訂股票池的基本資訊
    - 驗證股票池資料的合法性
    - 提供股票池的操作方法（新增、移除股票等）
    - 追蹤股票池的更新時間
    """
    pool_id: int
    user_id: int
    name: str
    symbols: List[str]
    updated_at: datetime
    
    @staticmethod
    def create(
        user_id: int,
        name: str,
        symbols: List[str],
        pool_id: Optional[int] = None
    ) -> "UserStockPool":
        """
        建立新的使用者股票池實體
        
        Args:
            user_id: 使用者 ID（整數）
            name: 股票池名稱
            symbols: 股票代碼列表
            pool_id: 股票池 ID（可選，如果不提供則由資料庫自動生成，設為0）
            
        Returns:
            新的 UserStockPool 實體
            
        Raises:
            ValueError: 股票池資料不合法
        """
        # 驗證使用者 ID
        if user_id is None or user_id <= 0:
            raise ValueError("User ID must be a positive integer")
        
        # 驗證股票池名稱
        if not name or not name.strip():
            raise ValueError("Stock pool name cannot be empty")
        
        # 驗證股票代碼列表
        if symbols is None:
            symbols = []
        
        # 過濾空字串和重複的股票代碼
        symbols = [s.strip().upper() for s in symbols if s and s.strip()]
        symbols = list(dict.fromkeys(symbols))  # 移除重複，保持順序
        
        # 如果未提供 pool_id，設為 0（讓資料庫自動生成）
        if pool_id is None:
            pool_id = 0
        elif pool_id < 0:
            raise ValueError("Pool ID must be a non-negative integer")
        
        return UserStockPool(
            pool_id=pool_id,
            user_id=user_id,
            name=name.strip(),
            symbols=symbols,
            updated_at=datetime.utcnow()
        )
    
    def add_symbol(self, symbol: str) -> None:
        """
        新增股票代碼到股票池
        
        Args:
            symbol: 股票代碼
            
        Raises:
            ValueError: 股票代碼不合法
        """
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        symbol = symbol.strip().upper()
        
        # 檢查是否已存在
        if symbol not in self.symbols:
            self.symbols.append(symbol)
            self.touch()  # 更新時間戳
    
    def remove_symbol(self, symbol: str) -> bool:
        """
        從股票池移除股票代碼
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否成功移除（如果股票代碼不存在則返回 False）
        """
        if not symbol or not symbol.strip():
            return False
        
        symbol = symbol.strip().upper()
        
        if symbol in self.symbols:
            self.symbols.remove(symbol)
            self.touch()  # 更新時間戳
            return True
        
        return False
    
    def update_name(self, new_name: str) -> None:
        """
        更新股票池名稱
        
        Args:
            new_name: 新的股票池名稱
            
        Raises:
            ValueError: 股票池名稱不合法
        """
        if not new_name or not new_name.strip():
            raise ValueError("Stock pool name cannot be empty")
        
        self.name = new_name.strip()
        self.touch()  # 更新時間戳
    
    def update_symbols(self, new_symbols: List[str]) -> None:
        """
        更新股票代碼列表
        
        Args:
            new_symbols: 新的股票代碼列表
            
        Raises:
            ValueError: 股票代碼列表不合法
        """
        if new_symbols is None:
            raise ValueError("Symbols list cannot be None")
        
        # 過濾空字串和重複的股票代碼
        symbols = [s.strip().upper() for s in new_symbols if s and s.strip()]
        symbols = list(dict.fromkeys(symbols))  # 移除重複，保持順序
        
        self.symbols = symbols
        self.touch()  # 更新時間戳
    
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
    
    def touch(self) -> None:
        """
        更新時間戳
        
        用於標記股票池已被修改
        """
        self.updated_at = datetime.utcnow()


