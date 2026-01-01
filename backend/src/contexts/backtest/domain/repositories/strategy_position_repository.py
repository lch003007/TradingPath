"""
strategy_position_repository.py - StrategyPositionRepository 介面
定義策略持倉儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict


class StrategyPositionRepository(ABC):
    """
    StrategyPositionRepository 介面
    
    定義策略持倉儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    注意：此 Repository 用於取得策略的持倉資訊
    實際的持倉實體可能在其他 Context 中定義
    此處僅定義介面，實作時需要透過 Adapter 或其他方式取得持倉資訊
    
    責任：
    - 提供策略持倉的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[Dict]:
        """
        根據策略 ID 查詢持倉列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            持倉資訊字典列表
            每個字典應包含至少以下欄位：
            - symbol: 股票代碼
            - quantity: 持倉數量
            - avg_price: 平均成本價
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id_and_symbol(
        self,
        strategy_id: int,
        symbol: str
    ) -> Optional[Dict]:
        """
        根據策略 ID 和股票代碼查詢持倉
        
        Args:
            strategy_id: 策略 ID（整數）
            symbol: 股票代碼
            
        Returns:
            持倉資訊字典，如果不存在則返回 None
        """
        pass

