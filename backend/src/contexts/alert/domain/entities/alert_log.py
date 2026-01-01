"""
alert_log.py - AlertLog 實體
定義監督產生的 Alert Log 領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType


@dataclass
class AlertLog:
    """
    AlertLog 領域實體
    
    監督產生的 Alert Log，包含價格資訊
    封裝警報日誌的業務邏輯和狀態變更
    
    責任：
    - 管理警報日誌的基本資訊
    - 驗證警報日誌資料的合法性
    - 提供警報日誌的操作方法
    - 記錄警報產生的時間和價格
    
    使用場景：
    - 監督服務產生警報時
    - 查詢警報歷史時
    - 分析警報統計時
    """
    alert_id: int
    monitor_config_id: int
    strategy_id: int
    symbol: str
    signal_type: SignalType
    timestamp: datetime
    price: float
    
    @staticmethod
    def create(
        monitor_config_id: int,
        strategy_id: int,
        symbol: str,
        signal_type: SignalType,
        price: float,
        timestamp: Optional[datetime] = None,
        alert_id: Optional[int] = None
    ) -> "AlertLog":
        """
        建立新的警報日誌實體
        
        Args:
            monitor_config_id: 監督設定 ID（必填，整數）
            strategy_id: 策略 ID（必填，整數）
            symbol: 股票代碼（必填）
            signal_type: 訊號類型（SignalType 值物件）
            price: 股票價格（必填）
            timestamp: 警報產生時間（可選，如果不提供則使用當前時間）
            alert_id: 警報 ID（可選，如果不提供則由資料庫自動生成，設為0）
            
        Returns:
            新的 AlertLog 實體
            
        Raises:
            ValueError: 警報日誌資料不合法
        """
        # 驗證監督設定 ID
        if monitor_config_id is None or monitor_config_id <= 0:
            raise ValueError("Monitor config ID must be a positive integer")
        
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise ValueError("Strategy ID must be a positive integer")
        
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 如果未提供 alert_id，設為 0（讓資料庫自動生成）
        if alert_id is None:
            alert_id = 0
        elif alert_id < 0:
            raise ValueError("Alert ID must be a non-negative integer")
        
        # 驗證價格
        if price < 0:
            raise ValueError("Price cannot be negative")
        
        # 使用當前時間（如果未提供）
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        return AlertLog(
            alert_id=alert_id,
            monitor_config_id=monitor_config_id,
            strategy_id=strategy_id,
            symbol=symbol.strip().upper(),
            signal_type=signal_type,
            timestamp=timestamp,
            price=price
        )
    
    def is_buy_alert(self) -> bool:
        """
        判斷是否為買入警報
        
        Returns:
            True 如果是買入警報，否則為 False
        """
        return self.signal_type.is_buy()
    
    def is_sell_alert(self) -> bool:
        """
        判斷是否為賣出警報
        
        Returns:
            True 如果是賣出警報，否則為 False
        """
        return self.signal_type.is_sell()
    
    def get_age_seconds(self) -> float:
        """
        取得警報產生至今的時間（秒）
        
        Returns:
            警報產生至今的時間（秒）
        """
        delta = datetime.utcnow() - self.timestamp
        return delta.total_seconds()


