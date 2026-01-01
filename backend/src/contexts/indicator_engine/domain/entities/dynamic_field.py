"""
dynamic_field.py - DynamicField 實體
定義動態欄位領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date


@dataclass
class DynamicField:
    """
    DynamicField 領域實體
    
    回測中會隨時間改變的動態欄位，例如 position_size, trailing_stop
    封裝動態欄位的業務邏輯和驗證
    """
    id: int
    backtest_id: int
    symbol: str
    date: date
    field_name: str
    value: float
    
    @staticmethod
    def create(
        backtest_id: int,
        symbol: str,
        date: date,
        field_name: str,
        value: float
    ) -> "DynamicField":
        """
        建立新的動態欄位實體
        
        Args:
            backtest_id: 回測 ID（整數）
            symbol: 股票代碼
            date: 日期
            field_name: 欄位名稱（例如 "position_size", "trailing_stop"）
            value: 欄位值
            
        Returns:
            新的 DynamicField 實體
            
        Raises:
            ValueError: 欄位資料不合法
        """
        # 驗證回測 ID
        if backtest_id is None or backtest_id <= 0:
            raise ValueError("Backtest ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 驗證日期
        if date is None:
            raise ValueError("Date cannot be None")
        
        # 驗證欄位名稱
        if not field_name or not field_name.strip():
            raise ValueError("Field name cannot be empty")
        
        # 驗證欄位值
        if not isinstance(value, (int, float)):
            raise ValueError("Field value must be numeric")
        
        return DynamicField(
            id=0,  # 新實體，ID 由資料庫生成（注意：此表使用複合主鍵，id可能不被使用）
            backtest_id=backtest_id,
            symbol=symbol.upper().strip(),
            date=date,
            field_name=field_name.strip(),
            value=float(value)
        )
    
    def validate_value_range(self, min_value: float = None, max_value: float = None) -> bool:
        """
        驗證欄位值是否在指定範圍內
        
        Args:
            min_value: 最小值（可選）
            max_value: 最大值（可選）
            
        Returns:
            是否在範圍內
        """
        if min_value is not None and self.value < min_value:
            return False
        if max_value is not None and self.value > max_value:
            return False
        return True
    
    def is_valid(self) -> bool:
        """
        檢查動態欄位是否有效
        
        Returns:
            是否有效
        """
        return (
            self.backtest_id is not None and self.backtest_id > 0 and
            self.symbol is not None and self.symbol.strip() != "" and
            self.date is not None and
            self.field_name is not None and self.field_name.strip() != "" and
            isinstance(self.value, (int, float))
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return (
            f"DynamicField(backtest_id={self.backtest_id}, symbol={self.symbol}, "
            f"date={self.date}, field_name={self.field_name}, value={self.value})"
        )
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"DynamicField(id={self.id}, backtest_id={self.backtest_id}, "
            f"symbol='{self.symbol}', date={self.date}, field_name='{self.field_name}', "
            f"value={self.value})"
        )




