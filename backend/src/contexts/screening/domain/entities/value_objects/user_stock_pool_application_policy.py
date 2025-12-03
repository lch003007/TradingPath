"""
user_stock_pool_application_policy.py - UserStockPoolApplicationPolicy 值物件
定義套用股票池策略
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ApplicationModeEnum(Enum):
    """
    套用股票池策略模式枚舉
    
    定義套用股票池的策略模式：
    - INTERSECTION: 交集模式（只保留同時在選股結果和股票池中的股票）
    - FILTER: 過濾模式（只保留在股票池中的選股結果）
    - PRIORITY: 優先模式（優先使用股票池中的股票，如果股票池為空則使用選股結果）
    """
    INTERSECTION = "INTERSECTION"
    FILTER = "FILTER"
    PRIORITY = "PRIORITY"


@dataclass(frozen=True)
class UserStockPoolApplicationPolicy:
    """
    UserStockPoolApplicationPolicy 值物件
    
    套用股票池策略，定義如何將使用者股票池套用到選股結果
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 定義套用股票池的策略模式
    - 驗證策略模式的合法性
    - 提供策略描述
    
    使用場景：
    - 選股時套用使用者股票池
    - 定義選股結果與股票池的交互方式
    """
    mode: ApplicationModeEnum
    description: str
    
    @staticmethod
    def create(
        mode: str,
        description: Optional[str] = None
    ) -> "UserStockPoolApplicationPolicy":
        """
        建立新的套用股票池策略值物件
        
        Args:
            mode: 策略模式字串（"INTERSECTION"、"FILTER"、"PRIORITY"）
            description: 策略描述（可選）
            
        Returns:
            新的 UserStockPoolApplicationPolicy 值物件
            
        Raises:
            ValueError: 策略模式不合法
        """
        if not mode or not mode.strip():
            raise ValueError("Application mode cannot be empty")
        
        mode_upper = mode.strip().upper()
        
        try:
            enum_mode = ApplicationModeEnum(mode_upper)
        except ValueError:
            valid_modes = [e.value for e in ApplicationModeEnum]
            raise ValueError(
                f"Invalid application mode: {mode}. "
                f"Valid modes are: {', '.join(valid_modes)}"
            )
        
        if description is None:
            # 根據模式生成預設描述
            descriptions = {
                ApplicationModeEnum.INTERSECTION: "交集模式：只保留同時在選股結果和股票池中的股票",
                ApplicationModeEnum.FILTER: "過濾模式：只保留在股票池中的選股結果",
                ApplicationModeEnum.PRIORITY: "優先模式：優先使用股票池中的股票，如果股票池為空則使用選股結果"
            }
            description = descriptions[enum_mode]
        
        return UserStockPoolApplicationPolicy(
            mode=enum_mode,
            description=description.strip()
        )
    
    @staticmethod
    def intersection(description: Optional[str] = None) -> "UserStockPoolApplicationPolicy":
        """建立交集模式策略"""
        return UserStockPoolApplicationPolicy.create("INTERSECTION", description)
    
    @staticmethod
    def filter(description: Optional[str] = None) -> "UserStockPoolApplicationPolicy":
        """建立過濾模式策略"""
        return UserStockPoolApplicationPolicy.create("FILTER", description)
    
    @staticmethod
    def priority(description: Optional[str] = None) -> "UserStockPoolApplicationPolicy":
        """建立優先模式策略"""
        return UserStockPoolApplicationPolicy.create("PRIORITY", description)
    
    def is_intersection(self) -> bool:
        """檢查是否為交集模式"""
        return self.mode == ApplicationModeEnum.INTERSECTION
    
    def is_filter(self) -> bool:
        """檢查是否為過濾模式"""
        return self.mode == ApplicationModeEnum.FILTER
    
    def is_priority(self) -> bool:
        """檢查是否為優先模式"""
        return self.mode == ApplicationModeEnum.PRIORITY
    
    def __str__(self) -> str:
        """轉換為字串"""
        return f"{self.mode.value}: {self.description}"
    
    def __repr__(self) -> str:
        """物件表示"""
        return f"UserStockPoolApplicationPolicy(mode={self.mode.value}, description={self.description})"

