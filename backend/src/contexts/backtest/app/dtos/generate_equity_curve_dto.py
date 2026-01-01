"""
generate_equity_curve_dto.py - 生成資金曲線 DTO
定義生成資金曲線的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class GenerateEquityCurveInputDTO(BaseModel):
    """
    生成資金曲線輸入 DTO
    
    包含：
    - backtest_id: 回測任務 ID
    """
    backtest_id: int = Field(..., gt=0, description="回測任務 ID（整數）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "backtest_id": "backtest-001"
            }
        }


class GenerateEquityCurveOutputDTO(BaseModel):
    """
    生成資金曲線輸出 DTO
    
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

