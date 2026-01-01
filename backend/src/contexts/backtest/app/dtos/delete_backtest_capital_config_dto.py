"""
delete_backtest_capital_config_dto.py - 刪除回測資金設定 DTO
定義刪除（軟刪除）回測資金設定的輸出資料傳輸物件
"""

from pydantic import BaseModel, Field
from datetime import datetime


class DeleteBacktestCapitalConfigOutputDTO(BaseModel):
    """
    刪除回測資金設定輸出 DTO
    
    用於返回刪除（軟刪除）回測資金設定的結果
    """
    id: int = Field(..., description="資金設定 ID", examples=[1])
    success: bool = Field(..., description="刪除是否成功", examples=[True])
    deleted_at: datetime = Field(..., description="刪除時間（軟刪除）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "success": True,
                "deleted_at": "2025-01-03T10:00:00Z"
            }
        }

