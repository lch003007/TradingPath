"""
update_capital_pool_balance_dto.py - 更新資金池餘額 DTO
定義更新資金池餘額的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class UpdateCapitalPoolBalanceInputDTO(BaseModel):
    """
    更新資金池餘額輸入 DTO
    
    包含：
    - pool_id: 資金池 ID
    - adjust_amount: 調整金額（正數為增加，負數為減少）
    """
    pool_id: str = Field(..., description="資金池 ID")
    adjust_amount: float = Field(..., description="調整金額（正數為增加，負數為減少）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pool_id": "pool-001",
                "adjust_amount": 50000.0
            }
        }


class UpdateCapitalPoolBalanceOutputDTO(BaseModel):
    """
    更新資金池餘額輸出 DTO
    
    包含：
    - success: 是否成功
    - available_capital: 可用資金
    """
    success: bool = Field(..., description="是否成功")
    available_capital: float = Field(..., description="可用資金")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "available_capital": 150000.0
            }
        }


