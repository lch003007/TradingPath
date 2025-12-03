"""
trade_action.py - TradeAction 值物件
定義買賣動作受控詞彙值物件
"""

from dataclasses import dataclass
from enum import Enum


class TradeActionEnum(str, Enum):
    """
    交易動作枚舉
    
    定義可以執行的交易動作類型
    """
    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class TradeAction:
    """
    TradeAction 值物件
    
    買賣動作受控詞彙，用於表示交易的方向（買入或賣出）
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供交易動作的受控詞彙
    - 確保交易動作的一致性
    - 驗證交易動作的合法性
    
    使用場景：
    - TradeRecord 實體使用此值物件表示交易動作
    - OrderRequest 值物件使用此值物件表示下單方向
    """
    value: TradeActionEnum
    
    @staticmethod
    def create(value: str) -> "TradeAction":
        """
        建立新的 TradeAction 值物件
        
        Args:
            value: 交易動作字串（"BUY" 或 "SELL"）
            
        Returns:
            新的 TradeAction 值物件
            
        Raises:
            ValueError: 交易動作不合法
        """
        # 驗證交易動作
        if not value or not value.strip():
            raise ValueError("Trade action cannot be empty")
        
        value_upper = value.strip().upper()
        
        # 驗證是否為有效的交易動作
        try:
            action_enum = TradeActionEnum(value_upper)
        except ValueError:
            raise ValueError(f"Invalid trade action: {value}. Must be 'BUY' or 'SELL'")
        
        return TradeAction(value=action_enum)
    
    def is_buy(self) -> bool:
        """
        判斷是否為買入動作
        
        Returns:
            True 如果是買入動作，否則為 False
        """
        return self.value == TradeActionEnum.BUY
    
    def is_sell(self) -> bool:
        """
        判斷是否為賣出動作
        
        Returns:
            True 如果是賣出動作，否則為 False
        """
        return self.value == TradeActionEnum.SELL
    
    def __str__(self) -> str:
        """返回交易動作的字串表示"""
        return self.value.value

