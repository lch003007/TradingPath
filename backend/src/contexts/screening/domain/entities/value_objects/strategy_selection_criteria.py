"""
strategy_selection_criteria.py - StrategySelectionCriteria 值物件
定義策略選股條件
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class StrategySelectionCriteria:
    """
    StrategySelectionCriteria 值物件
    
    策略選股條件，用於定義策略選股的篩選規則
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 封裝策略選股的篩選條件
    - 驗證策略 ID 和參數的合法性
    - 提供條件查詢方法
    
    使用場景：
    - 策略選股時定義策略 ID 和參數
    - 傳遞策略選股條件給選股服務
    """
    strategy_id: str
    parameters: Dict[str, Any]
    
    @staticmethod
    def create(
        strategy_id: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> "StrategySelectionCriteria":
        """
        建立新的策略選股條件值物件
        
        Args:
            strategy_id: 策略 ID
            parameters: 策略參數字典（可選），例如：
                {
                    "min_score": 0.7,
                    "max_positions": 10,
                    "risk_level": "medium"
                }
            
        Returns:
            新的 StrategySelectionCriteria 值物件
            
        Raises:
            ValueError: 策略選股條件不合法
        """
        if not strategy_id or not strategy_id.strip():
            raise ValueError("Strategy ID cannot be empty")
        
        if parameters is None:
            parameters = {}
        
        if not isinstance(parameters, dict):
            raise ValueError("Parameters must be a dictionary")
        
        # 建立不可變的字典副本
        frozen_parameters = dict(parameters)
        
        return StrategySelectionCriteria(
            strategy_id=strategy_id.strip(),
            parameters=frozen_parameters
        )
    
    def get_parameter(self, key: str, default: Any = None) -> Any:
        """
        取得指定的策略參數值
        
        Args:
            key: 參數鍵
            default: 預設值（如果鍵不存在）
            
        Returns:
            參數值
        """
        return self.parameters.get(key, default)
    
    def has_parameter(self, key: str) -> bool:
        """
        檢查是否包含指定的策略參數
        
        Args:
            key: 參數鍵
            
        Returns:
            是否包含該參數
        """
        return key in self.parameters
    
    def get_all_parameters(self) -> Dict[str, Any]:
        """
        取得所有策略參數
        
        Returns:
            所有策略參數的字典副本
        """
        return dict(self.parameters)
    
    def is_empty_parameters(self) -> bool:
        """
        檢查策略參數是否為空
        
        Returns:
            是否為空
        """
        return len(self.parameters) == 0


