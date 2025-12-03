"""
stock_pool_snapshot.py - StockPoolSnapshot 值物件
定義股票池快照值物件，供其他服務使用
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class StockPoolSnapshot:
    """
    StockPoolSnapshot 值物件
    
    供其他服務使用的股票池快照，確保跨模組一致性
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供股票池的不可變快照
    - 確保跨模組使用時資料一致性
    - 記錄快照建立時間
    
    使用場景：
    - 回測服務需要股票池快照
    - 選股服務需要股票池快照
    - 報表服務需要股票池快照
    """
    pool_id: str
    name: str
    symbols: Tuple[str, ...]  # 使用 tuple 以確保不可變
    fetched_at: datetime
    
    @staticmethod
    def create(
        pool_id: str,
        name: str,
        symbols: List[str],
        fetched_at: Optional[datetime] = None
    ) -> "StockPoolSnapshot":
        """
        建立新的股票池快照
        
        Args:
            pool_id: 股票池 ID
            name: 股票池名稱
            symbols: 股票代碼列表
            fetched_at: 快照建立時間（可選，如果不提供則使用當前時間）
            
        Returns:
            新的 StockPoolSnapshot 值物件
            
        Raises:
            ValueError: 快照資料不合法
        """
        # 驗證股票池 ID
        if not pool_id or not pool_id.strip():
            raise ValueError("Pool ID cannot be empty")
        
        # 驗證股票池名稱
        if not name or not name.strip():
            raise ValueError("Stock pool name cannot be empty")
        
        # 驗證股票代碼列表
        if symbols is None:
            symbols = []
        
        # 過濾空字串和重複的股票代碼
        symbols = [s.strip().upper() for s in symbols if s and s.strip()]
        symbols = list(dict.fromkeys(symbols))  # 移除重複，保持順序
        
        # 使用當前時間（如果未提供）
        if fetched_at is None:
            fetched_at = datetime.utcnow()
        
        return StockPoolSnapshot(
            pool_id=pool_id.strip(),
            name=name.strip(),
            symbols=tuple(symbols) if isinstance(symbols, list) else symbols,  # 轉換為 tuple 以確保不可變
            fetched_at=fetched_at
        )
    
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

