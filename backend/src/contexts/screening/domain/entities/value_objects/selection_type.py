"""
selection_type.py - SelectionType 值物件
定義選股結果類型受控詞彙
"""

from dataclasses import dataclass
from enum import Enum


class SelectionTypeEnum(Enum):
    """
    選股結果類型枚舉
    
    定義選股結果的類型：
    - QUICK: 快速選股
    - STRATEGY: 策略選股
    - SMART: 智能選股
    - AI: AI 選股
    """
    QUICK = "QUICK"
    STRATEGY = "STRATEGY"
    SMART = "SMART"
    AI = "AI"


@dataclass(frozen=True)
class SelectionType:
    """
    SelectionType 值物件
    
    選股結果類型受控詞彙，確保選股結果類型的一致性
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 定義選股結果的類型
    - 驗證選股結果類型的合法性
    - 提供類型轉換和比較方法
    
    使用場景：
    - 標記選股結果的來源類型
    - 區分不同選股策略的結果
    """
    value: SelectionTypeEnum
    
    @staticmethod
    def create(value: str) -> "SelectionType":
        """
        建立新的選股結果類型值物件
        
        Args:
            value: 選股結果類型字串（"QUICK"、"STRATEGY"、"SMART"、"AI"）
            
        Returns:
            新的 SelectionType 值物件
            
        Raises:
            ValueError: 選股結果類型不合法
        """
        if not value or not value.strip():
            raise ValueError("Selection type cannot be empty")
        
        value_upper = value.strip().upper()
        
        try:
            enum_value = SelectionTypeEnum(value_upper)
        except ValueError:
            valid_types = [e.value for e in SelectionTypeEnum]
            raise ValueError(
                f"Invalid selection type: {value}. "
                f"Valid types are: {', '.join(valid_types)}"
            )
        
        return SelectionType(value=enum_value)
    
    @staticmethod
    def quick() -> "SelectionType":
        """建立快速選股類型"""
        return SelectionType(value=SelectionTypeEnum.QUICK)
    
    @staticmethod
    def strategy() -> "SelectionType":
        """建立策略選股類型"""
        return SelectionType(value=SelectionTypeEnum.STRATEGY)
    
    @staticmethod
    def smart() -> "SelectionType":
        """建立智能選股類型"""
        return SelectionType(value=SelectionTypeEnum.SMART)
    
    @staticmethod
    def ai() -> "SelectionType":
        """建立 AI 選股類型"""
        return SelectionType(value=SelectionTypeEnum.AI)
    
    def is_quick(self) -> bool:
        """檢查是否為快速選股類型"""
        return self.value == SelectionTypeEnum.QUICK
    
    def is_strategy(self) -> bool:
        """檢查是否為策略選股類型"""
        return self.value == SelectionTypeEnum.STRATEGY
    
    def is_smart(self) -> bool:
        """檢查是否為智能選股類型"""
        return self.value == SelectionTypeEnum.SMART
    
    def is_ai(self) -> bool:
        """檢查是否為 AI 選股類型"""
        return self.value == SelectionTypeEnum.AI
    
    def __str__(self) -> str:
        """轉換為字串"""
        return self.value.value
    
    def __repr__(self) -> str:
        """物件表示"""
        return f"SelectionType(value={self.value.value})"


