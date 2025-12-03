"""
strategy_language_adapter.py - StrategyLanguage 外部服務適配器
實作 StrategyLanguageService 介面，調用 StrategyLanguageContext 的服務
"""

from datetime import date
from typing import Dict, Any
from src.contexts.backtest.domain.services.strategy_language_service import StrategyLanguageService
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
    
    def evaluate(self, strategy_id: str, symbol: str, date: date) -> Dict[str, Any]:
        """
        評估策略對特定股票在指定日期的訊號
        
        Args:
            strategy_id: 策略 ID
            symbol: 股票代碼
            date: 日期
            
        Returns:
            策略評估結果字典，應包含至少以下欄位：
            - signal: 訊號類型（"BUY"、"SELL" 或 None）
            - confidence: 信心度（0.0 到 1.0 之間，可選）
            - 其他策略特定的評估結果
            
        Raises:
            ValueError: 如果策略 ID 不存在或參數無效
        """
        # TODO: 實際實作時需要調用 StrategyLanguageContext 的 Use Case Service
        # 例如：
        # from src.contexts.strategy_language.app import EvaluateStrategySignalUseCase
        # use_case = EvaluateStrategySignalUseCase(...)
        # result = use_case.execute(...)
        # 然後將結果轉換為字典格式
        
        logger.info(f"Evaluating strategy for strategy_id={strategy_id}, symbol={symbol}, date={date}")
        
        # 暫時返回空字典，實際實作時需要調用 StrategyLanguageContext 的服務
        raise NotImplementedError("StrategyLanguageAdapter.evaluate is not yet implemented. "
                                "Please inject StrategyLanguageContext's Use Case Service in Application layer.")

