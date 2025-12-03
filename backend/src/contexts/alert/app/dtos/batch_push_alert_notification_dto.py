"""
batch_push_alert_notification_dto.py - 批次推送警報通知 DTO
定義批次推送警報通知的輸入和輸出 DTO
"""

from typing import List
from pydantic import BaseModel, Field
from .push_alert_notification_dto import PushAlertNotificationInputDTO


class BatchPushAlertNotificationInputDTO(BaseModel):
    """
    批次推送警報通知輸入 DTO
    
    包含：
    - notifications: 警報通知列表
    """
    notifications: List[PushAlertNotificationInputDTO] = Field(..., description="警報通知列表", min_items=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "notifications": [
                    {
                        "monitor_config_id": "monitor-config-001",
                        "strategy_id": "strategy-001",
                        "symbol": "AAPL",
                        "signal_type": "BUY",
                        "message": "價格突破阻力位",
                        "price": 150.50
                    },
                    {
                        "monitor_config_id": "monitor-config-001",
                        "strategy_id": "strategy-001",
                        "symbol": "MSFT",
                        "signal_type": "SELL",
                        "message": "價格跌破支撐位",
                        "price": 350.25
                    }
                ]
            }
        }


class BatchPushAlertNotificationOutputDTO(BaseModel):
    """
    批次推送警報通知輸出 DTO
    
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


