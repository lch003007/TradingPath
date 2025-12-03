"""
create_monitor_config_dto.py - 建立監督設定 DTO
定義建立監督設定的輸入和輸出 DTO
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class CreateMonitorConfigInputDTO(BaseModel):
    """
    建立監督設定輸入 DTO
    
    包含：
    - user_id: 使用者 ID
    - strategy_id: 策略 ID
    - symbols: 股票代碼列表（可選）
    - stock_pool_id: 股票池 ID（可選）
    - execution_frequency: 執行頻率（Cron 表達式）
    """
    user_id: str = Field(..., description="使用者 ID")
    strategy_id: str = Field(..., description="策略 ID")
    symbols: Optional[List[str]] = Field(None, description="股票代碼列表（可選）")
    stock_pool_id: Optional[str] = Field(None, description="股票池 ID（可選）")
    execution_frequency: str = Field(..., description="執行頻率（Cron 表達式，例如 '0 * * * *'）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-001",
                "strategy_id": "strategy-001",
                "symbols": ["AAPL", "MSFT"],
                "stock_pool_id": None,
                "execution_frequency": "0 * * * *"
            }
        }


class CreateMonitorConfigOutputDTO(BaseModel):
    """
    建立監督設定輸出 DTO
    
    包含：
    - monitor_config_id: 監督設定 ID
    - success: 是否成功
    """
    monitor_config_id: str = Field(..., description="監督設定 ID")
    success: bool = Field(..., description="是否成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "monitor_config_id": "monitor-config-001",
                "success": True
            }
        }


