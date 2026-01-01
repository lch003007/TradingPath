"""
strategy_signal.py - StrategySignal 實體
定義策略對特定股票產生的訊號領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType


@dataclass
class StrategySignal:
    """
    StrategySignal 領域實體
    
    策略對特定股票產生的 BUY / SELL 訊號
    封裝策略訊號的業務邏輯和狀態變更
    
    責任：
    - 管理策略訊號的基本資訊
    - 驗證訊號資料的合法性
    - 提供訊號的操作方法
    - 記錄訊號產生的時間
    
    使用場景：
    - 策略評估服務產生訊號時
    - 監督服務讀取策略訊號時
    - 警報服務根據訊號產生警報時
    """
    strategy_id: int
    symbol: str
    timestamp: datetime
    signal_type: SignalType
    
    @staticmethod
    def create(
        strategy_id: int,
        symbol: str,
        signal_type: SignalType,
        timestamp: Optional[datetime] = None
    ) -> "StrategySignal":
        """
        建立新的策略訊號實體
        
        Args:
            strategy_id: 策略 ID（必填，整數）
            symbol: 股票代碼（必填）
            signal_type: 訊號類型（SignalType 值物件）
            timestamp: 訊號產生時間（可選，如果不提供則使用當前時間）
            
        Returns:
            新的 StrategySignal 實體
            
        Raises:
            ValueError: 訊號資料不合法
        """
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 使用當前時間（如果未提供）
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        return StrategySignal(
            strategy_id=strategy_id,
            symbol=symbol.strip().upper(),
            timestamp=timestamp,
            signal_type=signal_type
        )
    
    def is_buy_signal(self) -> bool:
        """
        判斷是否為買入訊號
        
        Returns:
            True 如果是買入訊號，否則為 False
        """
        return self.signal_type.is_buy()
    
    def is_sell_signal(self) -> bool:
        """
        判斷是否為賣出訊號
        
        Returns:
            True 如果是賣出訊號，否則為 False
        """
        return self.signal_type.is_sell()
    
    def get_age_seconds(self) -> float:
        """
        取得訊號產生至今的時間（秒）
        
        Returns:
            訊號產生至今的時間（秒）
        """
        delta = datetime.utcnow() - self.timestamp
        return delta.total_seconds()


