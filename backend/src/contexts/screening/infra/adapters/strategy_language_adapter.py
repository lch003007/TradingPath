"""
strategy_language_adapter.py - StrategyLanguage 外部服務適配器
實作 StrategyLanguageService 介面，調用 StrategyLanguageContext 的服務
"""

from typing import Dict, Any
from src.contexts.screening.domain.services.strategy_language_service import StrategyLanguageService
from src.core.logger.logger import logger


class StrategyLanguageAdapter(StrategyLanguageService):
    """
    StrategyLanguage 外部服務適配器
    
    實作 StrategyLanguageService 介面
    調用 StrategyLanguageContext 的 Application 層服務
    """
    
    def __init__(self):
        """初始化 StrategyLanguage 適配器"""
        # 注意：實際實作時需要注入 StrategyLanguageContext 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
    def evaluate_strategy(
        self,
        strategy_id: str,
        symbol: str,
        parameters: Dict[str, Any]
    ) -> bool:
        """
        評估策略對指定股票的適用性
        
        Args:
            strategy_id: 策略 ID
            symbol: 股票代碼
            parameters: 策略參數字典，例如：
                {
                    "min_score": 0.7,
                    "max_positions": 10,
                    "risk_level": "medium"
                }
            
        Returns:
            策略評估結果（True 表示符合策略條件，False 表示不符合）
        """
        # TODO: 實際實作時需要調用 StrategyLanguageContext 的 Use Case Service
        # 例如：
        # from src.contexts.strategy_language.app import EvaluateStrategyConditionUseCase
        # use_case = EvaluateStrategyConditionUseCase(...)
        # result = use_case.execute(...)
        # return result.evaluated
        
        logger.info(f"Evaluating strategy for strategy_id={strategy_id}, symbol={symbol}, parameters={parameters}")
        
        # 暫時返回 False，實際實作時需要調用 StrategyLanguageContext 的服務
        raise NotImplementedError("StrategyLanguageAdapter.evaluate_strategy is not yet implemented. "
                                "Please inject StrategyLanguageContext's Use Case Service in Application layer.")


