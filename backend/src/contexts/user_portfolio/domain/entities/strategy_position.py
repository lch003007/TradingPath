"""
strategy_position.py - StrategyPosition 實體
定義策略持倉領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class StrategyPosition:
    """
    StrategyPosition 領域實體
    
    使用者在某策略下的持倉資料
    封裝策略持倉的業務邏輯和狀態變更
    
    責任：
    - 管理策略持倉的基本資訊
    - 驗證持倉資料的合法性
    - 提供持倉的操作方法（更新數量、價格等）
    - 追蹤持倉的更新時間
    - 計算持倉價值
    """
    position_id: int
    strategy_id: int
    user_id: int
    symbol: str
    quantity: float
    avg_price: float
    updated_at: datetime
    
    @staticmethod
    def create(
        strategy_id: int,
        user_id: int,
        symbol: str,
        quantity: float,
        avg_price: float,
        position_id: Optional[int] = None
    ) -> "StrategyPosition":
        """
        建立新的策略持倉實體
        
        Args:
            strategy_id: 策略 ID（整數）
            user_id: 使用者 ID（整數）
            symbol: 股票代碼
            quantity: 持倉數量
            avg_price: 平均價格
            position_id: 持倉 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 StrategyPosition 實體
            
        Raises:
            ValueError: 持倉資料不合法
        """
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy ID must be a positive integer")
        
        # 驗證使用者 ID
        if user_id is None or user_id <= 0:
            raise ValueError("User ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 驗證持倉數量
        if quantity < 0:
            raise ValueError("Quantity cannot be negative")
        
        # 驗證平均價格
        if avg_price < 0:
            raise ValueError("Average price cannot be negative")
        
        # 驗證 position_id（如果提供）
        if position_id is not None and position_id <= 0:
            raise ValueError("Position ID must be a positive integer if provided")
        
        # 如果未提供 position_id，則設為 0（讓資料庫自動生成）
        if position_id is None:
            position_id = 0
        
        return StrategyPosition(
            position_id=position_id,
            strategy_id=strategy_id,
            user_id=user_id,
            symbol=symbol.strip().upper(),
            quantity=quantity,
            avg_price=avg_price,
            updated_at=datetime.utcnow()
        )
    
    def update_quantity(self, new_quantity: float) -> None:
        """
        更新持倉數量
        
        Args:
            new_quantity: 新的持倉數量
            
        Raises:
            ValueError: 持倉數量不合法
        """
        if new_quantity < 0:
            raise ValueError("Quantity cannot be negative")
        
        self.quantity = new_quantity
        self.touch()
    
    def add_quantity(self, additional_quantity: float, price: float) -> None:
        """
        增加持倉數量（並更新平均價格）
        
        Args:
            additional_quantity: 要增加的數量
            price: 買入價格
            
        Raises:
            ValueError: 數量或價格不合法
        """
        if additional_quantity <= 0:
            raise ValueError("Additional quantity must be positive")
        
        if price < 0:
            raise ValueError("Price cannot be negative")
        
        # 計算新的平均價格（加權平均）
        total_value = (self.quantity * self.avg_price) + (additional_quantity * price)
        total_quantity = self.quantity + additional_quantity
        
        if total_quantity > 0:
            self.avg_price = total_value / total_quantity
        
        self.quantity = total_quantity
        self.touch()
    
    def reduce_quantity(self, reduce_quantity: float) -> None:
        """
        減少持倉數量（平均價格保持不變）
        
        Args:
            reduce_quantity: 要減少的數量
            
        Raises:
            ValueError: 數量不合法或持倉數量不足
        """
        if reduce_quantity <= 0:
            raise ValueError("Reduce quantity must be positive")
        
        if reduce_quantity > self.quantity:
            raise ValueError(f"Insufficient quantity. Current: {self.quantity}, Requested: {reduce_quantity}")
        
        self.quantity -= reduce_quantity
        self.touch()
    
    def update_price(self, new_price: float) -> None:
        """
        更新平均價格（僅在特殊情況下使用，例如調整）
        
        Args:
            new_price: 新的平均價格
            
        Raises:
            ValueError: 價格不合法
        """
        if new_price < 0:
            raise ValueError("Price cannot be negative")
        
        self.avg_price = new_price
        self.touch()
    
    def get_value(self, current_price: Optional[float] = None) -> float:
        """
        取得持倉價值
        
        Args:
            current_price: 當前價格（可選，如果不提供則使用平均價格）
            
        Returns:
            持倉價值
        """
        price = current_price if current_price is not None else self.avg_price
        return self.quantity * price
    
    def get_cost(self) -> float:
        """
        取得持倉成本（使用平均價格）
        
        Returns:
            持倉成本
        """
        return self.quantity * self.avg_price
    
    def get_profit_loss(self, current_price: float) -> float:
        """
        計算損益
        
        Args:
            current_price: 當前價格
            
        Returns:
            損益（正數為盈利，負數為虧損）
        """
        if current_price < 0:
            raise ValueError("Current price cannot be negative")
        
        current_value = self.get_value(current_price)
        cost = self.get_cost()
        return current_value - cost
    
    def get_profit_loss_rate(self, current_price: float) -> float:
        """
        計算損益率
        
        Args:
            current_price: 當前價格
            
        Returns:
            損益率（0.0 表示無損益，正數為盈利率，負數為虧損率）
        """
        cost = self.get_cost()
        if cost == 0:
            return 0.0
        
        profit_loss = self.get_profit_loss(current_price)
        return profit_loss / cost
    
    def is_empty(self) -> bool:
        """
        檢查持倉是否為空
        
        Returns:
            是否為空
        """
        return self.quantity == 0
    
    def touch(self) -> None:
        """
        更新時間戳
        
        用於標記持倉已被修改
        """
        self.updated_at = datetime.utcnow()


