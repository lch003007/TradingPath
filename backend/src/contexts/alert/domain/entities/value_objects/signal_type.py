"""
signal_type.py - SignalType 值物件
定義訊號受控詞彙值物件
"""

from dataclasses import dataclass
from enum import Enum


class SignalTypeEnum(str, Enum):
    """
    訊號類型枚舉
    
    定義策略可以產生的訊號類型
    """
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class SignalType:
    """
    SignalType 值物件
    
    訊號受控詞彙，用於表示策略對特定股票產生的買入或賣出訊號
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供訊號類型的受控詞彙
    - 確保訊號類型的一致性
    - 驗證訊號類型的合法性
    
    使用場景：
    - StrategySignal 實體使用此值物件表示訊號類型
    - AlertLog 實體使用此值物件記錄訊號類型
    - AlertNotificationMessage 值物件使用此值物件
    """
    value: SignalTypeEnum
    
    @staticmethod
    def create(value: str) -> "SignalType":
        """
        建立新的 SignalType 值物件
        
        Args:
            value: 訊號類型字串（"BUY" 或 "SELL"）
            
        Returns:
            新的 SignalType 值物件
            
        Raises:
            ValueError: 訊號類型不合法
        """
        # 驗證訊號類型
        if not value or not value.strip():
            raise ValueError("Signal type cannot be empty")
        
        value_upper = value.strip().upper()
        
        # 驗證是否為有效的訊號類型
        try:
            signal_enum = SignalTypeEnum(value_upper)
        except ValueError:
            raise ValueError(f"Invalid signal type: {value}. Must be 'BUY' or 'SELL'")
        
        return SignalType(value=signal_enum)
    
    def is_buy(self) -> bool:
        """
        判斷是否為買入訊號
        
        Returns:
            True 如果是買入訊號，否則為 False
        """
        return self.value == SignalTypeEnum.BUY
    
    def is_sell(self) -> bool:
        """
        判斷是否為賣出訊號
        
        Returns:
            True 如果是賣出訊號，否則為 False
        """
        return self.value == SignalTypeEnum.SELL
    
    def __str__(self) -> str:
        """返回訊號類型的字串表示"""
        return self.value.value


