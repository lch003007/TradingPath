"""
indicator_engine_adapter.py - IndicatorEngine 外部服務適配器
實作 IndicatorEngineService 介面，調用 IndicatorEngineContext 的服務
"""

from typing import Dict, Any, Optional
from src.contexts.screening.domain.services.indicator_engine_service import IndicatorEngineService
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
    
    def get_indicator(
        self,
        symbol: str,
        indicator_key: str,
        params: Dict[str, Any]
    ) -> Optional[float]:
        """
        取得指定股票的技術指標值
        
        Args:
            symbol: 股票代碼
            indicator_key: 指標鍵（例如 "SMA"、"EMA"、"RSI" 等）
            params: 指標參數字典，例如：
                {
                    "period": 20,
                    "alpha": 0.5
                }
            
        Returns:
            指標值，如果無法計算則返回 None
        """
        # TODO: 實際實作時需要調用 IndicatorEngineContext 的 Use Case Service
        # 例如：
        # from src.contexts.indicator_engine.app import CalculateTechnicalIndicatorUseCase
        # use_case = CalculateTechnicalIndicatorUseCase(...)
        # result = use_case.execute(...)
        # return result.value
        
        logger.info(f"Getting indicator value for symbol={symbol}, indicator_key={indicator_key}, params={params}")
        
        # 暫時返回 None，實際實作時需要調用 IndicatorEngineContext 的服務
        raise NotImplementedError("IndicatorEngineAdapter.get_indicator is not yet implemented. "
                                "Please inject IndicatorEngineContext's Use Case Service in Application layer.")


