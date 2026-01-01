"""
value_objects.py - MarketData Context 值物件
定義 MarketStockSnapshot 值物件
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any


@dataclass(frozen=True)
class MarketStockSnapshot:
    """
    MarketStockSnapshot 值物件
    
    市場當前股票清單快照
    封裝市場快照的不可變性和驗證邏輯
    """
    symbols: List[str]
    ticker_data: List[Dict[str, Any]]  # 完整的 ticker 資料列表
    timestamp: datetime
    
    def __post_init__(self):
        """
        驗證快照資料
        """
        if not isinstance(self.symbols, list):
            raise ValueError("Symbols must be a list")
        
        if not isinstance(self.ticker_data, list):
            raise ValueError("Ticker data must be a list")
        
        if len(self.symbols) == 0:
            raise ValueError("Symbols list cannot be empty")
        
        if len(self.symbols) != len(self.ticker_data):
            raise ValueError("Symbols and ticker_data must have the same length")
        
        # 驗證所有股票代碼格式
        for symbol in self.symbols:
            if not isinstance(symbol, str) or len(symbol.strip()) == 0:
                raise ValueError(f"Invalid symbol format: {symbol}")
        
        # 標準化股票代碼為大寫
        object.__setattr__(self, 'symbols', [s.upper().strip() for s in self.symbols])
    
    def get_symbol_count(self) -> int:
        """
        取得股票數量
        
        Returns:
            股票數量
        """
        return len(self.symbols)
    
    def contains_symbol(self, symbol: str) -> bool:
        """
        檢查是否包含指定股票代碼
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否包含該股票代碼
        """
        return symbol.upper().strip() in self.symbols
    
    def __str__(self) -> str:
        """字串表示"""
        return f"MarketStockSnapshot(symbols_count={len(self.symbols)}, timestamp={self.timestamp})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"MarketStockSnapshot(symbols={self.symbols}, timestamp={self.timestamp})"
        )




