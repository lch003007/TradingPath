"""
parse_strategy_operator_dto.py - 解析策略運算子 DTO
定義解析策略運算子的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class StrategyOperatorDTO(BaseModel):
    """
    策略運算子 DTO
    用於 DTO 傳輸的策略運算子結構
    """
    code: str = Field(..., description="運算子代碼")
    symbol: str = Field(..., description="運算子符號")
    description: str = Field(..., description="運算子描述")


class ParseStrategyOperatorInputDTO(BaseModel):
    """
    解析策略運算子輸入 DTO
    
    包含：
    - operator_str: 運算子字串
    """
    operator_str: str = Field(..., description="運算子字串")
    
    class Config:
        json_schema_extra = {
            "example": {
                "operator_str": "GT"
            }
        }


class ParseStrategyOperatorOutputDTO(BaseModel):
    """
    解析策略運算子輸出 DTO
    
    包含：
    - operator: 策略運算子
    """
    operator: StrategyOperatorDTO = Field(..., description="策略運算子")
    
    class Config:
        json_schema_extra = {
            "example": {
                "operator": {
                    "code": "GT",
                    "symbol": ">",
                    "description": "大於"
                }
            }
        }


