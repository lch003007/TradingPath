"""
alert_notification_message.py - AlertNotificationMessage 值物件
定義推送通知之標準格式值物件
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType


@dataclass(frozen=True)
class AlertNotificationMessage:
    """
    AlertNotificationMessage 值物件
    
    推送通知之標準格式，用於向使用者發送監督產生的警報通知
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供統一的警報通知格式
    - 確保通知訊息的完整性
    - 封裝通知訊息的業務邏輯
    
    使用場景：
    - 監督服務產生警報時，使用此值物件格式化通知訊息
    - 通知服務使用此值物件發送推播通知
    - 記錄服務使用此值物件記錄通知歷史
    """
    monitor_config_id: int
    strategy_id: int
    symbol: str
    signal_type: SignalType
    message: str
    price: float
    timestamp: datetime
    
    @staticmethod
    def create(
        monitor_config_id: int,
        strategy_id: int,
        symbol: str,
        signal_type: SignalType,
        message: str,
        price: float,
        timestamp: Optional[datetime] = None
    ) -> "AlertNotificationMessage":
        """
        建立新的 AlertNotificationMessage 值物件
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            signal_type: 訊號類型（SignalType 值物件）
            message: 通知訊息
            price: 股票價格
            timestamp: 通知時間（可選，如果不提供則使用當前時間）
            
        Returns:
            新的 AlertNotificationMessage 值物件
            
        Raises:
            ValueError: 通知訊息資料不合法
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
        
        # 驗證通知訊息
        if not message or not message.strip():
            raise ValueError("Message cannot be empty")
        
        # 驗證價格
        if price < 0:
            raise ValueError("Price cannot be negative")
        
        # 使用當前時間（如果未提供）
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        return AlertNotificationMessage(
            monitor_config_id=monitor_config_id,
            strategy_id=strategy_id,
            symbol=symbol.strip().upper(),
            signal_type=signal_type,
            message=message.strip(),
            price=price,
            timestamp=timestamp
        )
    
    def get_formatted_message(self) -> str:
        """
        取得格式化的通知訊息
        
        Returns:
            格式化的通知訊息字串
        """
        signal_str = "買入" if self.signal_type.is_buy() else "賣出"
        return f"[{self.symbol}] {signal_str}訊號 - {self.message} (價格: {self.price})"
    
    def to_dict(self) -> dict:
        """
        轉換為字典格式
        
        Returns:
            通知訊息的字典表示
        """
        return {
            "monitor_config_id": self.monitor_config_id,
            "strategy_id": self.strategy_id,
            "symbol": self.symbol,
            "signal_type": str(self.signal_type),
            "message": self.message,
            "price": self.price,
            "timestamp": self.timestamp.isoformat()
        }


