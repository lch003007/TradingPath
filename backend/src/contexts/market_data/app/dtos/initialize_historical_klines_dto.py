"""
initialize_historical_klines_dto.py - 初始化歷史 K 線 DTO
定義初始化歷史 K 線的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class InitializeHistoricalKlinesInputDTO(BaseModel):
    """
    初始化歷史 K 線輸入 DTO
    
    無需輸入參數
    """
    pass
    
    class Config:
        json_schema_extra = {
            "example": {}
        }


class InitializeHistoricalKlinesOutputDTO(BaseModel):
    """
    初始化歷史 K 線輸出 DTO
    
    包含：
    - success: 是否成功
    - records_loaded: 載入的記錄數
    """
    success: bool = Field(..., description="是否成功")
    records_loaded: int = Field(..., description="載入的記錄數")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "records_loaded": 1000
            }
        }




