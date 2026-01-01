"""
position_snapshot.py - PositionSnapshot 值物件
定義持倉快照值物件，供其他服務使用
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(frozen=True)
class PositionSnapshot:
    """
    PositionSnapshot 值物件
    
    供回測或監督使用的持倉快照資料
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供持倉的不可變快照
    - 確保跨模組使用時資料一致性
    - 記錄快照建立時間
    - 計算持倉價值
    
    使用場景：
    - 回測服務需要持倉快照
    - 監督服務需要持倉快照
    - 報表服務需要持倉快照
    """
    strategy_id: int
    symbol: str
    quantity: float
    avg_price: float
    value: float
    fetched_at: datetime
    
    @staticmethod
    def create(
        strategy_id: int,
        symbol: str,
        quantity: float,
        avg_price: float,
        value: Optional[float] = None,
        fetched_at: Optional[datetime] = None
    ) -> "PositionSnapshot":
        """
        建立新的持倉快照
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            quantity: 持倉數量
            avg_price: 平均價格
            value: 持倉價值（可選，如果不提供則計算為 quantity * avg_price）
            fetched_at: 快照建立時間（可選，如果不提供則使用當前時間）
            
        Returns:
            新的 PositionSnapshot 值物件
            
        Raises:
            ValueError: 快照資料不合法
        """
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 驗證持倉數量
        if quantity < 0:
            raise ValueError("Quantity cannot be negative")
        
        # 驗證平均價格
        if avg_price < 0:
            raise ValueError("Average price cannot be negative")
        
        # 計算持倉價值（如果未提供）
        if value is None:
            value = quantity * avg_price
        
        # 驗證持倉價值
        if value < 0:
            raise ValueError("Value cannot be negative")
        
        # 使用當前時間（如果未提供）
        if fetched_at is None:
            fetched_at = datetime.utcnow()
        
        return PositionSnapshot(
            strategy_id=strategy_id,
            symbol=symbol.strip().upper(),
            quantity=quantity,
            avg_price=avg_price,
            value=value,
            fetched_at=fetched_at
        )
    
    def get_value(self) -> float:
        """
        取得持倉價值
        
        Returns:
            持倉價值
        """
        return self.value
    
    def get_cost(self) -> float:
        """
        取得持倉成本（使用平均價格）
        
        Returns:
            持倉成本
        """
        return self.quantity * self.avg_price
    
    def is_empty(self) -> bool:
        """
        檢查持倉是否為空
        
        Returns:
            是否為空
        """
        return self.quantity == 0


