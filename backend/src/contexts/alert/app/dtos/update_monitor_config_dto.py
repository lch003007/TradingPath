"""
update_monitor_config_dto.py - 更新監督設定 DTO
定義更新監督設定的輸入和輸出 DTO
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class UpdateMonitorConfigInputDTO(BaseModel):
    """
    更新監督設定輸入 DTO
    
    包含：
    - monitor_config_id: 監督設定 ID
    - symbols: 股票代碼列表（可選）
    - stock_pool_id: 股票池 ID（可選）
    - execution_frequency: 執行頻率（Cron 表達式，可選）
    """
    monitor_config_id: str = Field(..., description="監督設定 ID")
    symbols: Optional[List[str]] = Field(None, description="股票代碼列表（可選）")
    stock_pool_id: Optional[str] = Field(None, description="股票池 ID（可選）")
    execution_frequency: Optional[str] = Field(None, description="執行頻率（Cron 表達式，可選）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "monitor_config_id": "monitor-config-001",
                "symbols": ["AAPL", "MSFT", "GOOGL"],
                "stock_pool_id": None,
                "execution_frequency": "0 0 * * *"
            }
        }


class UpdateMonitorConfigOutputDTO(BaseModel):
    """
    更新監督設定輸出 DTO
    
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


