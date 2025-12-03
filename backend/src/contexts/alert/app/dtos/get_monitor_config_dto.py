"""
get_monitor_config_dto.py - 取得監督設定 DTO
定義取得監督設定的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class MonitorConfigDTO(BaseModel):
    """
    監督設定 DTO
    
    用於在應用層傳輸監督設定資料
    """
    monitor_config_id: str
    user_id: str
    strategy_id: str
    symbols: List[str]
    stock_pool_id: Optional[str]
    snapshot_stock_pool_symbols: List[str]
    execution_frequency: str


class GetMonitorConfigInputDTO(BaseModel):
    """
    取得監督設定輸入 DTO
    
    包含：
    - monitor_config_id: 監督設定 ID
    """
    monitor_config_id: str = Field(..., description="監督設定 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "monitor_config_id": "monitor-config-001"
            }
        }


class GetMonitorConfigOutputDTO(BaseModel):
    """
    取得監督設定輸出 DTO
    
    包含：
    - config: 監督設定 DTO
    """
    config: MonitorConfigDTO = Field(..., description="監督設定 DTO")
    
    class Config:
        json_schema_extra = {
            "example": {
                "config": {
                    "monitor_config_id": "monitor-config-001",
                    "user_id": "user-001",
                    "strategy_id": "strategy-001",
                    "symbols": ["AAPL", "MSFT"],
                    "stock_pool_id": None,
                    "snapshot_stock_pool_symbols": [],
                    "execution_frequency": "0 * * * *"
                }
            }
        }


