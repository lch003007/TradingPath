"""
value_objects.py - IndicatorEngine Context 值物件
定義 IndicatorCacheKey 和 DerivedFieldExpression 值物件
"""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class IndicatorCacheKey:
    """
    IndicatorCacheKey 值物件
    
    技術指標 cache 的 key 組成
    封裝 cache key 的不可變性和驗證邏輯
    """
    symbol: str
    date: date
    indicator_name: str
    params_hash: str
    
    def __post_init__(self):
        """
        驗證 cache key 資料
        """
        if not isinstance(self.symbol, str) or not self.symbol.strip():
            raise ValueError("Symbol must be a non-empty string")
        
        if self.date is None:
            raise ValueError("Date cannot be None")
        
        if not isinstance(self.indicator_name, str) or not self.indicator_name.strip():
            raise ValueError("Indicator name must be a non-empty string")
        
        if not isinstance(self.params_hash, str) or not self.params_hash.strip():
            raise ValueError("Params hash must be a non-empty string")
        
        # 標準化股票代碼為大寫
        object.__setattr__(self, 'symbol', self.symbol.upper().strip())
        object.__setattr__(self, 'indicator_name', self.indicator_name.strip().upper())
        object.__setattr__(self, 'params_hash', self.params_hash.strip())
    
    def to_string(self) -> str:
        """
        轉換為字串格式的 cache key
        
        Returns:
            字串格式的 cache key
        """
        return f"{self.symbol}:{self.date.isoformat()}:{self.indicator_name}:{self.params_hash}"
    
    def __str__(self) -> str:
        """字串表示"""
        return self.to_string()
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"IndicatorCacheKey(symbol='{self.symbol}', date={self.date}, "
            f"indicator_name='{self.indicator_name}', params_hash='{self.params_hash}')"
        )


@dataclass(frozen=True)
class DerivedFieldExpression:
    """
    DerivedFieldExpression 值物件
    
    用於解析計算 Derived Fields 的表達式 VO
    封裝表達式的不可變性和驗證邏輯
    """
    raw: str
    
    def __post_init__(self):
        """
        驗證表達式資料
        """
        if not isinstance(self.raw, str):
            raise ValueError("Expression raw must be a string")
        
        if not self.raw.strip():
            raise ValueError("Expression raw cannot be empty")
        
        # 標準化表達式（去除首尾空白）
        object.__setattr__(self, 'raw', self.raw.strip())
    
    def is_empty(self) -> bool:
        """
        檢查表達式是否為空
        
        Returns:
            是否為空
        """
        return not self.raw or not self.raw.strip()
    
    def get_length(self) -> int:
        """
        取得表達式長度
        
        Returns:
            表達式長度
        """
        return len(self.raw)
    
    def __str__(self) -> str:
        """字串表示"""
        return f"DerivedFieldExpression(raw='{self.raw}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return f"DerivedFieldExpression(raw='{self.raw}')"




