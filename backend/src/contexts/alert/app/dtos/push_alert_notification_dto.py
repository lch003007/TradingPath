"""
push_alert_notification_dto.py - 推送警報通知 DTO
定義推送警報通知的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class PushAlertNotificationInputDTO(BaseModel):
    """
    推送警報通知輸入 DTO
    
    包含：
    - monitor_config_id: 監督設定 ID
    - strategy_id: 策略 ID
    - symbol: 股票代碼
    - signal_type: 訊號類型（"BUY" 或 "SELL"）
    - message: 通知訊息
    - price: 股票價格
    """
    monitor_config_id: str = Field(..., description="監督設定 ID")
    strategy_id: str = Field(..., description="策略 ID")
    symbol: str = Field(..., description="股票代碼")
    signal_type: str = Field(..., description="訊號類型（'BUY' 或 'SELL'）")
    message: str = Field(..., description="通知訊息")
    price: float = Field(..., gt=0, description="股票價格（必須大於 0）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "monitor_config_id": "monitor-config-001",
                "strategy_id": "strategy-001",
                "symbol": "AAPL",
                "signal_type": "BUY",
                "message": "價格突破阻力位",
                "price": 150.50
            }
        }


class PushAlertNotificationOutputDTO(BaseModel):
    """
    推送警報通知輸出 DTO
    
    包含：
    - success: 是否成功
    """
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True
            }
        }


