"""
trade_record.py - TradeRecord 實體
定義回測買賣紀錄領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.contexts.backtest.domain.errors.backtest_errors import TradeRecordError


@dataclass
class TradeRecord:
    """
    TradeRecord 領域實體
    
    回測買賣紀錄，記錄每次交易的詳細資訊
    封裝交易紀錄的業務邏輯和狀態變更
    
    責任：
    - 管理交易紀錄的基本資訊
    - 驗證交易紀錄資料的合法性
    - 提供交易紀錄的操作方法
    
    使用場景：
    - 回測引擎記錄交易時
    - 查詢交易歷史時
    - 計算交易統計時
    """
    backtest_id: int
    symbol: str
    date: date
    action: TradeAction
    price: float
    quantity: float
    fee: float
    
    @staticmethod
    def create(
        backtest_id: int,
        symbol: str,
        date: date,
        action: TradeAction,
        price: float,
        quantity: float,
        fee: float = 0.0
    ) -> "TradeRecord":
        """
        建立新的交易紀錄實體
        
        Args:
            backtest_id: 回測任務 ID（整數）
            symbol: 股票代碼
            date: 交易日期
            action: 交易動作（TradeAction 值物件）
            price: 交易價格（必須 > 0）
            quantity: 交易數量（必須 > 0）
            fee: 交易手續費（預設為 0.0，必須 >= 0）
            
        Returns:
            新的 TradeRecord 實體
            
        Raises:
            TradeRecordError: 交易紀錄資料不合法
        """
        # 驗證回測任務 ID
        if backtest_id is None or backtest_id <= 0:
            raise TradeRecordError("Backtest ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise TradeRecordError("Symbol cannot be empty")
        
        # 驗證價格
        if price <= 0:
            raise TradeRecordError(f"Price must be greater than 0, got {price}")
        
        # 驗證數量
        if quantity <= 0:
            raise TradeRecordError(f"Quantity must be greater than 0, got {quantity}")
        
        # 驗證手續費
        if fee < 0:
            raise TradeRecordError(f"Fee must be greater than or equal to 0, got {fee}")
        
        return TradeRecord(
            backtest_id=backtest_id,
            symbol=symbol.strip().upper(),
            date=date,
            action=action,
            price=price,
            quantity=quantity,
            fee=fee
        )
    
    def get_total_value(self) -> float:
        """
        計算交易總金額（不含手續費）
        
        Returns:
            交易總金額（price * quantity）
        """
        return self.price * self.quantity
    
    def get_total_cost(self) -> float:
        """
        計算交易總成本（含手續費）
        
        Returns:
            交易總成本（price * quantity + fee）
        """
        return self.get_total_value() + self.fee
    
    def is_buy(self) -> bool:
        """
        判斷是否為買入交易
        
        Returns:
            True 如果是買入交易，否則為 False
        """
        return self.action.is_buy()
    
    def is_sell(self) -> bool:
        """
        判斷是否為賣出交易
        
        Returns:
            True 如果是賣出交易，否則為 False
        """
        return self.action.is_sell()

