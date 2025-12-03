"""
technical_indicator.py - TechnicalIndicator 實體
定義技術指標領域實體和業務邏輯
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict


@dataclass
class TechnicalIndicator:
    """
    TechnicalIndicator 領域實體
    
    代表一個技術指標的結果，例如 SMA, EMA, RSI 等
    封裝技術指標的業務邏輯和驗證
    """
    id: int
    name: str
    parameters: Dict[str, float]
    value: float
    computed_at: datetime
    
    @staticmethod
    def create(
        name: str,
        parameters: Dict[str, float],
        value: float,
        computed_at: datetime
    ) -> "TechnicalIndicator":
        """
        建立新的技術指標實體
        
        Args:
            name: 指標名稱（例如 "SMA", "EMA", "RSI"）
            parameters: 指標參數字典（例如 {"period": 20}）
            value: 指標計算結果值
            computed_at: 計算時間
            
        Returns:
            新的 TechnicalIndicator 實體
            
        Raises:
            ValueError: 指標資料不合法
        """
        # 驗證指標名稱
        if not name or not name.strip():
            raise ValueError("Indicator name cannot be empty")
        
        # 驗證參數
        if parameters is None:
            raise ValueError("Parameters cannot be None")
        
        # 驗證參數值
        for param_name, param_value in parameters.items():
            if not isinstance(param_name, str) or not param_name.strip():
                raise ValueError(f"Parameter name '{param_name}' is invalid")
            if not isinstance(param_value, (int, float)):
                raise ValueError(f"Parameter value for '{param_name}' must be numeric")
            if param_value < 0:
                raise ValueError(f"Parameter value for '{param_name}' cannot be negative")
        
        # 驗證計算值
        if not isinstance(value, (int, float)):
            raise ValueError("Indicator value must be numeric")
        
        # 驗證計算時間
        if computed_at is None:
            raise ValueError("Computed at time cannot be None")
        
        return TechnicalIndicator(
            id=0,  # 新實體，ID 由資料庫生成
            name=name.strip().upper(),
            parameters=parameters,
            value=float(value),
            computed_at=computed_at
        )
    
    def validate_value_range(self, min_value: float = None, max_value: float = None) -> bool:
        """
        驗證指標值是否在指定範圍內
        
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
    
    def get_parameter(self, param_name: str) -> float:
        """
        取得指定參數值
        
        Args:
            param_name: 參數名稱
            
        Returns:
            參數值
            
        Raises:
            KeyError: 參數不存在
        """
        if param_name not in self.parameters:
            raise KeyError(f"Parameter '{param_name}' not found")
        return self.parameters[param_name]
    
    def has_parameter(self, param_name: str) -> bool:
        """
        檢查是否包含指定參數
        
        Args:
            param_name: 參數名稱
            
        Returns:
            是否包含該參數
        """
        return param_name in self.parameters
    
    def is_valid(self) -> bool:
        """
        檢查指標是否有效
        
        Returns:
            是否有效
        """
        return (
            self.name is not None and self.name.strip() != "" and
            self.parameters is not None and
            isinstance(self.value, (int, float)) and
            self.computed_at is not None
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return f"TechnicalIndicator(name={self.name}, value={self.value}, computed_at={self.computed_at})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"TechnicalIndicator(id={self.id}, name='{self.name}', "
            f"parameters={self.parameters}, value={self.value}, "
            f"computed_at={self.computed_at})"
        )




