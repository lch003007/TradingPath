"""
strategy_language_service.py - StrategyLanguageService 介面
定義策略語言服務的抽象介面
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import Dict, Any


class StrategyLanguageService(ABC):
    """
    StrategyLanguageService 介面
    
    定義策略語言服務的操作方法
    實作應在 Infrastructure 層提供（透過 Adapter 或其他方式）
    
    責任：
    - 提供策略評估的方法
    - 確保策略評估的一致性
    
    注意：此服務用於評估策略對特定股票的訊號
    實際的策略評估可能在其他 Context（如 StrategyLanguage）中定義
    此處僅定義介面，實作時需要透過 Adapter 或其他方式取得策略評估結果
    """
    
    @abstractmethod
    def evaluate(self, strategy_id: int, symbol: str, date: date) -> Dict[str, Any]:
        """
        評估策略對特定股票在指定日期的訊號
        
        Args:
            strategy_id: 策略 ID（整數）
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
        pass

