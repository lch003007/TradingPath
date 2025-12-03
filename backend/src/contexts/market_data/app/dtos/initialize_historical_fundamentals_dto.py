"""
initialize_historical_fundamentals_dto.py - 初始化歷史基本面 DTO
定義初始化歷史基本面的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class InitializeHistoricalFundamentalsInputDTO(BaseModel):
    """
    初始化歷史基本面輸入 DTO
    
    無需輸入參數
    """
    pass
    
    class Config:
        json_schema_extra = {
            "example": {}
        }


class InitializeHistoricalFundamentalsOutputDTO(BaseModel):
    """
    初始化歷史基本面輸出 DTO
    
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
                "records_loaded": 500
            }
        }




