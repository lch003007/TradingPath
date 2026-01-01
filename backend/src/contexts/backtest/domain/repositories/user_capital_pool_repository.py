"""
user_capital_pool_repository.py - UserCapitalPoolRepository 介面
定義使用者資金池儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import Optional


class UserCapitalPoolRepository(ABC):
    """
    UserCapitalPoolRepository 介面
    
    定義使用者資金池儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    注意：此 Repository 用於取得使用者資金池資訊
    實際的資金池實體可能在其他 Context（如 UserPortfolio）中定義
    此處僅定義介面，實作時需要透過 Adapter 或其他方式取得資金池資訊
    
    責任：
    - 提供使用者資金池的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def find_by_id(self, user_capital_pool_id: int) -> Optional[dict]:
        """
        根據 ID 查詢使用者資金池資訊
        
        Args:
            user_capital_pool_id: 使用者資金池 ID（整數）
            
        Returns:
            資金池資訊字典，如果不存在則返回 None
            字典應包含至少以下欄位：
            - user_capital_pool_id: 資金池 ID
            - user_id: 使用者 ID
            - initial_capital: 初始資金
            - current_capital: 當前資金
        """
        pass
    
    @abstractmethod
    def get_available_capital(self, user_capital_pool_id: int) -> float:
        """
        取得可用資金
        
        Args:
            user_capital_pool_id: 使用者資金池 ID（整數）
            
        Returns:
            可用資金金額（>= 0）
            
        Raises:
            ValueError: 如果資金池不存在
        """
        pass

