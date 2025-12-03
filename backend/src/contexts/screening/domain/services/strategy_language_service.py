"""
strategy_language_service.py - StrategyLanguage Service 介面
定義策略語言服務介面
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class StrategyLanguageService(ABC):
    """
    StrategyLanguageService 介面
    
    定義策略語言服務的操作
    此介面在 Domain 層定義，實作在 Infrastructure 層（透過 Adapter）
    
    責任：
    - 定義評估策略的方法
    - 不包含業務邏輯，只定義服務契約
    
    使用場景：
    - 策略選股時需要評估策略對股票的適用性
    - 選股時需要根據策略條件進行篩選
    """
    
    @abstractmethod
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
        pass


