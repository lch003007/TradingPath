"""
indicator_engine_service.py - IndicatorEngine Service 介面
定義指標引擎服務介面
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class IndicatorEngineService(ABC):
    """
    IndicatorEngineService 介面
    
    定義指標引擎服務的操作
    此介面在 Domain 層定義，實作在 Infrastructure 層（透過 Adapter）
    
    責任：
    - 定義取得技術指標值的方法
    - 不包含業務邏輯，只定義服務契約
    
    使用場景：
    - 選股時需要取得股票的技術指標值（如 SMA、EMA、RSI 等）
    - 選股時需要根據技術指標進行篩選
    """
    
    @abstractmethod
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
        pass


