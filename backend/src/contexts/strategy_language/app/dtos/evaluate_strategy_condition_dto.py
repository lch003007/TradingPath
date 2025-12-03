"""
evaluate_strategy_condition_dto.py - 評估策略條件 DTO
定義評估策略條件的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class EvaluateStrategyConditionInputDTO(BaseModel):
    """
    評估策略條件輸入 DTO
    
    包含：
    - condition_id: 條件 ID
    - symbol: 股票代碼
    """
    condition_id: str = Field(..., description="條件 ID")
    symbol: str = Field(..., description="股票代碼")
    
    class Config:
        json_schema_extra = {
            "example": {
                "condition_id": "condition-001",
                "symbol": "AAPL"
            }
        }


class EvaluateStrategyConditionOutputDTO(BaseModel):
    """
    評估策略條件輸出 DTO
    
    包含：
    - result: 評估結果（布林值）
    """
    result: bool = Field(..., description="評估結果")
    
    class Config:
        json_schema_extra = {
            "example": {
                "result": True
            }
        }


