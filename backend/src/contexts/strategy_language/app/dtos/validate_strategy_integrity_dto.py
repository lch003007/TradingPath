"""
validate_strategy_integrity_dto.py - 驗證策略完整性 DTO
定義驗證策略完整性的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class ValidateStrategyIntegrityInputDTO(BaseModel):
    """
    驗證策略完整性輸入 DTO
    
    注意：此 DTO 目前不需要輸入參數，驗證邏輯會從路徑參數中取得 strategy_id
    """
    pass


class ValidateStrategyIntegrityOutputDTO(BaseModel):
    """
    驗證策略完整性輸出 DTO
    
    包含：
    - is_valid: 是否有效
    - message: 驗證訊息
    """
    is_valid: bool = Field(..., description="是否有效")
    message: str = Field(..., description="驗證訊息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "is_valid": True,
                "message": "策略完整性驗證通過"
            }
        }


