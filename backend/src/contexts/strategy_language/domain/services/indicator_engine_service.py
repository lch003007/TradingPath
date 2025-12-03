"""
indicator_engine_service.py - IndicatorEngine Service 介面
定義指標引擎服務的抽象介面（跨 Context 服務）
"""

from abc import ABC, abstractmethod

from src.contexts.strategy_language.domain.entities.value_objects.strategy_operand import StrategyOperand


class IndicatorEngineService(ABC):
    """
    IndicatorEngine Service 介面
    
    定義指標引擎服務的操作方法
    用於跨 Context 調用 IndicatorEngineContext 的服務
    實作應在 Infrastructure 層提供（作為外部服務適配器）
    """
    
    @abstractmethod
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
        pass








