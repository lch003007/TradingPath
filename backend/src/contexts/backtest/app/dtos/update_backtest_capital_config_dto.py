"""
update_backtest_capital_config_dto.py - 更新回測資金設定 DTO
定義更新回測資金設定的輸入輸出資料傳輸物件
"""

from pydantic import BaseModel, Field, field_validator
from decimal import Decimal
from datetime import datetime
from typing import Optional


class UpdateBacktestCapitalConfigInputDTO(BaseModel):
    """
    更新回測資金設定輸入 DTO
    
    用於接收更新回測資金設定的請求資料
    """
    name: Optional[str] = Field(
        None,
        description="使用者自訂名稱（例如：保守 10 萬、激進 100 萬）",
        min_length=1,
        max_length=255,
        examples=["保守 10 萬", "激進 100 萬"]
    )
    initial_capital: Optional[Decimal] = Field(
        None,
        description="初始資金（必須大於 0）",
        gt=0,
        decimal_places=2,
        examples=[100000.00, 1000000.00]
    )
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """驗證名稱不為空（如果提供）"""
        if v is not None:
            if not v.strip():
                raise ValueError("名稱不能為空")
            return v.strip()
        return v
    
    @field_validator("initial_capital")
    @classmethod
    def validate_initial_capital(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """驗證初始資金大於 0（如果提供）"""
        if v is not None and v <= 0:
            raise ValueError("初始資金必須大於 0")
        return v
    
    def model_validate_for_update(self) -> dict:
        """返回需要更新的欄位（排除 None 值）"""
        data = self.model_dump(exclude_unset=True)
        return {k: v for k, v in data.items() if v is not None}
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "保守 20 萬",
                "initial_capital": 200000.00
            }
        }


class UpdateBacktestCapitalConfigOutputDTO(BaseModel):
    """
    更新回測資金設定輸出 DTO
    
    用於返回更新回測資金設定的結果
    """
    id: int = Field(..., description="資金設定 ID", examples=[1])
    name: str = Field(..., description="使用者自訂名稱", examples=["保守 20 萬"])
    initial_capital: Decimal = Field(..., description="初始資金", examples=[200000.00])
    updated_at: datetime = Field(..., description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "保守 20 萬",
                "initial_capital": 200000.00,
                "updated_at": "2025-01-02T10:00:00Z"
            }
        }

