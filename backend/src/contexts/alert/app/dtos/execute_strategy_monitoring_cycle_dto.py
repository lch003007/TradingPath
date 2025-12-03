"""
execute_strategy_monitoring_cycle_dto.py - 執行策略監督週期 DTO
定義執行策略監督週期的輸入和輸出 DTO
"""

from pydantic import BaseModel, Field


class ExecuteStrategyMonitoringCycleInputDTO(BaseModel):
    """
    執行策略監督週期輸入 DTO
    
    包含：
    - task_id: 任務 ID
    """
    task_id: str = Field(..., description="任務 ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "task_id": "task-001"
            }
        }


class ExecuteStrategyMonitoringCycleOutputDTO(BaseModel):
    """
    執行策略監督週期輸出 DTO
    
    包含：
    - success: 是否成功
    - alerts_generated: 產生的警報數量
    """
    success: bool = Field(..., description="是否成功")
    alerts_generated: int = Field(..., description="產生的警報數量", ge=0)
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "alerts_generated": 5
            }
        }


