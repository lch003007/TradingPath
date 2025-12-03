"""
initialize_stock_list_dto.py - 初始化股票清單 DTO
定義初始化股票清單的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class InitializeStockListInputDTO(BaseModel):
    """
    初始化股票清單輸入 DTO
    
    無需輸入參數
    """
    pass
    
    class Config:
        json_schema_extra = {
            "example": {}
        }


class InitializeStockListOutputDTO(BaseModel):
    """
    初始化股票清單輸出 DTO
    
    包含：
    - success: 是否成功
    - total_stocks: 總股票數量
    """
    success: bool = Field(..., description="是否成功")
    total_stocks: int = Field(..., description="總股票數量")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "total_stocks": 100
            }
        }




