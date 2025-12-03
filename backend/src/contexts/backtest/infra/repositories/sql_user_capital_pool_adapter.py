"""
sql_user_capital_pool_adapter.py - UserCapitalPoolRepository 實作
使用 SQLAlchemy 實作 UserCapitalPoolRepository 介面
注意：此為 Adapter，實際資金池資料可能在其他 Context 中
"""

from typing import Optional
from src.core.db.connection import get_session
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.core.logger.logger import logger


class SqlUserCapitalPoolAdapter(UserCapitalPoolRepository):
    """
    UserCapitalPoolRepository 實作（Adapter）
    
    實作 UserCapitalPoolRepository 介面
    注意：實際的資金池資料可能在其他 Context（如 UserPortfolio）中定義
    此處僅提供介面實作，實際調用邏輯需要在 Application 層完成依賴注入
    """
    
    def __init__(self):
        """初始化 UserCapitalPoolAdapter"""
        # 注意：實際實作時需要注入其他 Context 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
    def find_by_id(self, user_capital_pool_id: str) -> Optional[dict]:
        """
        根據 ID 查詢使用者資金池資訊
        
        Args:
            user_capital_pool_id: 使用者資金池 ID
            
        Returns:
            資金池資訊字典，如果不存在則返回 None
            字典應包含至少以下欄位：
            - user_capital_pool_id: 資金池 ID
            - user_id: 使用者 ID
            - initial_capital: 初始資金
            - current_capital: 當前資金
        """
        # TODO: 實際實作時需要調用其他 Context（如 UserPortfolio）的 Use Case Service
        # 例如：
        # from src.contexts.user_portfolio.app import GetUserCapitalPoolUseCase
        # use_case = GetUserCapitalPoolUseCase(...)
        # result = use_case.execute(...)
        # 然後將結果轉換為字典格式
        
        logger.info(f"Getting user capital pool for pool_id={user_capital_pool_id}")
        
        # 暫時返回 None，實際實作時需要調用其他 Context 的服務
        raise NotImplementedError("SqlUserCapitalPoolAdapter.find_by_id is not yet implemented. "
                                "Please inject UserPortfolioContext's Use Case Service in Application layer.")
    
    def get_available_capital(self, user_capital_pool_id: str) -> float:
        """
        取得可用資金
        
        Args:
            user_capital_pool_id: 使用者資金池 ID
            
        Returns:
            可用資金金額（>= 0）
            
        Raises:
            ValueError: 如果資金池不存在
        """
        # TODO: 實際實作時需要調用其他 Context（如 UserPortfolio）的 Use Case Service
        # 例如：
        # from src.contexts.user_portfolio.app import GetAvailableCapitalUseCase
        # use_case = GetAvailableCapitalUseCase(...)
        # result = use_case.execute(...)
        # return result.available_capital
        
        logger.info(f"Getting available capital for pool_id={user_capital_pool_id}")
        
        # 暫時返回 0.0，實際實作時需要調用其他 Context 的服務
        raise NotImplementedError("SqlUserCapitalPoolAdapter.get_available_capital is not yet implemented. "
                                "Please inject UserPortfolioContext's Use Case Service in Application layer.")

