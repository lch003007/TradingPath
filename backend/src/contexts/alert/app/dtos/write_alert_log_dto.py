"""
write_alert_log_dto.py - 寫入警報日誌 DTO
定義寫入警報日誌的輸入和輸出 DTO
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class WriteAlertLogInputDTO(BaseModel):
    """
    寫入警報日誌輸入 DTO
    
    包含：
    - alert_id: 警報 ID（可選，如果不提供則由系統生成）
    - monitor_config_id: 監督設定 ID
    - strategy_id: 策略 ID
    - symbol: 股票代碼
    - signal_type: 訊號類型（"BUY" 或 "SELL"）
    - timestamp: 時間戳
    - price: 股票價格
    """
    alert_id: Optional[str] = Field(None, description="警報 ID（可選，如果不提供則由系統生成）")
    monitor_config_id: str = Field(..., description="監督設定 ID")
    strategy_id: str = Field(..., description="策略 ID")
    symbol: str = Field(..., description="股票代碼")
    signal_type: str = Field(..., description="訊號類型（'BUY' 或 'SELL'）")
    timestamp: datetime = Field(..., description="時間戳")
    price: float = Field(..., gt=0, description="股票價格（必須大於 0）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "alert_id": "alert-001",
                "monitor_config_id": "monitor-config-001",
                "strategy_id": "strategy-001",
                "symbol": "AAPL",
                "signal_type": "BUY",
                "timestamp": "2024-01-15T10:30:00",
                "price": 150.50
            }
        }


class WriteAlertLogOutputDTO(BaseModel):
    """
    寫入警報日誌輸出 DTO
    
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

