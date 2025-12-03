"""
sync_daily_klines_dto.py - 同步每日 K 線 DTO
定義同步每日 K 線的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class SyncDailyKlinesInputDTO(BaseModel):
    """
    同步每日 K 線輸入 DTO
    
    無需輸入參數
    """
    pass
    
    class Config:
        json_schema_extra = {
            "example": {}
        }


class SyncDailyKlinesOutputDTO(BaseModel):
    """
    同步每日 K 線輸出 DTO
    
    包含：
    - success: 是否成功
    - updated_records: 更新的記錄數
    """
    success: bool = Field(..., description="是否成功")
    updated_records: int = Field(..., description="更新的記錄數")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "updated_records": 50
            }
        }




