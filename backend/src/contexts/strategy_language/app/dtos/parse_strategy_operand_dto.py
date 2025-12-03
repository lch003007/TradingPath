"""
parse_strategy_operand_dto.py - 解析策略運算元 DTO
定義解析策略運算元的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class StrategyOperandDTO(BaseModel):
    """
    策略運算元 DTO
    用於 DTO 傳輸的策略運算元結構
    """
    type: str = Field(..., description="運算元類型（CONSTANT, INDICATOR, FIELD）")
    value: str = Field(..., description="運算元值")


class ParseStrategyOperandInputDTO(BaseModel):
    """
    解析策略運算元輸入 DTO
    
    包含：
    - operand_str: 運算元字串
    """
    operand_str: str = Field(..., description="運算元字串")
    
    class Config:
        json_schema_extra = {
            "example": {
                "operand_str": "SMA(20)"
            }
        }


class ParseStrategyOperandOutputDTO(BaseModel):
    """
    解析策略運算元輸出 DTO
    
    包含：
    - operand: 策略運算元
    """
    operand: StrategyOperandDTO = Field(..., description="策略運算元")
    
    class Config:
        json_schema_extra = {
            "example": {
                "operand": {
                    "type": "INDICATOR",
                    "value": "SMA(20)"
                }
            }
        }


