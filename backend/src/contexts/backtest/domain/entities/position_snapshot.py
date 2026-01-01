"""
position_snapshot.py - PositionSnapshot 實體
定義回測過程中每日持倉資訊領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from src.contexts.backtest.domain.errors.backtest_errors import PositionSnapshotError


@dataclass
class PositionSnapshot:
    """
    PositionSnapshot 領域實體
    
    回測過程中每日持倉資訊，記錄特定日期的持倉狀態
    封裝持倉快照的業務邏輯和狀態變更
    
    責任：
    - 管理持倉快照的基本資訊
    - 驗證持倉快照資料的合法性
    - 確保持倉快照的不變條件（invariants）
    - 提供持倉快照的操作方法
    
    不變條件（Invariants）：
    - quantity >= 0
    - value >= 0
    
    使用場景：
    - 回測引擎記錄每日持倉時
    - 查詢特定日期的持倉狀態時
    - 計算資金曲線時
    """
    backtest_id: int
    symbol: str
    date: date
    quantity: float
    avg_price: float
    value: float
    
    @staticmethod
    def create(
        backtest_id: int,
        symbol: str,
        date: date,
        quantity: float,
        avg_price: float,
        value: Optional[float] = None
    ) -> "PositionSnapshot":
        """
        建立新的持倉快照實體
        
        Args:
            backtest_id: 回測任務 ID（整數）
            symbol: 股票代碼
            date: 日期
            quantity: 持倉數量（必須 >= 0）
            avg_price: 平均成本價
            value: 持倉市值（可選，如果不提供則計算為 quantity * avg_price）
            
        Returns:
            新的 PositionSnapshot 實體
            
        Raises:
            PositionSnapshotError: 持倉快照資料不合法
        """
        # 驗證回測任務 ID
        if backtest_id is None or backtest_id <= 0:
            raise PositionSnapshotError("Backtest ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise PositionSnapshotError("Symbol cannot be empty")
        
        # 驗證數量（不變條件：quantity >= 0）
        if quantity < 0:
            raise PositionSnapshotError(f"Quantity must be greater than or equal to 0, got {quantity}")
        
        # 驗證平均成本價
        if avg_price < 0:
            raise PositionSnapshotError(f"Average price must be greater than or equal to 0, got {avg_price}")
        
        # 計算持倉市值（如果不提供）
        if value is None:
            value = quantity * avg_price
        else:
            # 驗證市值（不變條件：value >= 0）
            if value < 0:
                raise PositionSnapshotError(f"Value must be greater than or equal to 0, got {value}")
        
        return PositionSnapshot(
            backtest_id=backtest_id,
            symbol=symbol.strip().upper(),
            date=date,
            quantity=quantity,
            avg_price=avg_price,
            value=value
        )
    
    def update_quantity(self, new_quantity: float, new_avg_price: float) -> None:
        """
        更新持倉數量和平均成本價
        
        Args:
            new_quantity: 新的持倉數量（必須 >= 0）
            new_avg_price: 新的平均成本價
            
        Raises:
            PositionSnapshotError: 如果更新後違反不變條件
        """
        # 驗證數量（不變條件：quantity >= 0）
        if new_quantity < 0:
            raise PositionSnapshotError(f"Quantity must be greater than or equal to 0, got {new_quantity}")
        
        # 驗證平均成本價
        if new_avg_price < 0:
            raise PositionSnapshotError(f"Average price must be greater than or equal to 0, got {new_avg_price}")
        
        self.quantity = new_quantity
        self.avg_price = new_avg_price
        # 重新計算市值
        self.value = self.quantity * self.avg_price
    
    def update_value(self, new_value: float) -> None:
        """
        更新持倉市值
        
        Args:
            new_value: 新的持倉市值（必須 >= 0）
            
        Raises:
            PositionSnapshotError: 如果更新後違反不變條件
        """
        # 驗證市值（不變條件：value >= 0）
        if new_value < 0:
            raise PositionSnapshotError(f"Value must be greater than or equal to 0, got {new_value}")
        
        self.value = new_value
    
    def has_position(self) -> bool:
        """
        判斷是否有持倉
        
        Returns:
            True 如果有持倉（quantity > 0），否則為 False
        """
        return self.quantity > 0
    
    def _validate_invariants(self) -> None:
        """
        驗證不變條件
        
        Raises:
            PositionSnapshotError: 如果違反不變條件
        """
        # 驗證數量 >= 0
        if self.quantity < 0:
            raise PositionSnapshotError("Invariant violation: Quantity must be greater than or equal to 0")
        
        # 驗證市值 >= 0
        if self.value < 0:
            raise PositionSnapshotError("Invariant violation: Value must be greater than or equal to 0")

