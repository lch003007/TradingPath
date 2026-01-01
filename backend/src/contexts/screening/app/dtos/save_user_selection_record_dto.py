"""
save_user_selection_record_dto.py - 儲存使用者選股記錄 DTO
定義儲存使用者選股記錄的輸入輸出資料傳輸物件
"""

from typing import List
from pydantic import BaseModel, Field


class SaveUserSelectionRecordInputDTO(BaseModel):
    """
    儲存使用者選股記錄輸入 DTO
    
    用於接收儲存使用者選股記錄的請求參數
    """
    selection_id: int = Field(default=0, description="選股結果 ID（可選，如果不提供則由資料庫自動生成）")
    user_id: int = Field(..., description="使用者 ID")
    type: str = Field(..., description="選股結果類型：QUICK、STRATEGY、SMART、AI")
    symbols: List[str] = Field(..., description="股票代碼列表（必須非空）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "selection_id": 0,
                "user_id": 1,
                "type": "QUICK",
                "symbols": ["AAPL", "MSFT", "GOOGL"]
            }
        }


class SaveUserSelectionRecordOutputDTO(BaseModel):
    """
    儲存使用者選股記錄輸出 DTO
    
    用於返回儲存操作的結果
    """
    success: bool = Field(..., description="是否儲存成功")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True
            }
        }


