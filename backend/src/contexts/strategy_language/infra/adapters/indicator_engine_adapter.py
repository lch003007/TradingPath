"""
indicator_engine_adapter.py - IndicatorEngine 外部服務適配器
實作 IndicatorEngineService 介面，調用 IndicatorEngineContext 的服務
"""

from src.contexts.strategy_language.domain.services.indicator_engine_service import IndicatorEngineService
from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand, OperandType
from src.core.logger.logger import logger


class IndicatorEngineAdapter(IndicatorEngineService):
    """
    IndicatorEngine 外部服務適配器
    
    實作 IndicatorEngineService 介面
    調用 IndicatorEngineContext 的 Application 層服務
    """
    
    def __init__(self):
        """初始化 IndicatorEngine 適配器"""
        # 注意：實際實作時需要注入 IndicatorEngineContext 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
    def get_indicator_values(
        self,
        strategy_id: str,
        symbol: str,
        operand: StrategyOperand
    ) -> float:
        """
        取得指標值
        
        Args:
            strategy_id: 策略 ID
            symbol: 股票代碼
            operand: 策略運算元（必須是 INDICATOR 類型）
            
        Returns:
            指標值
            
        Raises:
            ValueError: 如果 operand 不是 INDICATOR 類型
        """
        # 驗證運算元類型
        if not operand.is_indicator():
            raise ValueError(f"Operand must be INDICATOR type, got {operand.type.value}")
        
        # TODO: 實際實作時需要調用 IndicatorEngineContext 的 Use Case Service
        # 例如：
        # from src.contexts.indicator_engine.app import CalculateTechnicalIndicatorUseCase
        # use_case = CalculateTechnicalIndicatorUseCase(...)
        # result = use_case.execute(...)
        # return result.value
        
        logger.info(f"Getting indicator value for strategy_id={strategy_id}, symbol={symbol}, operand={operand.value}")
        
        # 暫時返回 0.0，實際實作時需要調用 IndicatorEngineContext 的服務
        raise NotImplementedError("IndicatorEngineAdapter.get_indicator_values is not yet implemented. "
                                "Please inject IndicatorEngineContext's Use Case Service in Application layer.")





