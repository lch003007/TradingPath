"""
sql_user_capital_pool_adapter.py - UserCapitalPoolRepository 實作
使用 SQLAlchemy 實作 UserCapitalPoolRepository 介面

注意：此 Adapter 原本依賴 user_portfolio Context 的 UserCapitalPoolRepository，
但 user_portfolio 中的 capital pool 邏輯已被移除。
此 Adapter 目前無法使用，需要更新為使用 backtest_capital_config 或移除。

TODO: 更新 backtest 相關 Use Cases 以使用新的 backtest_capital_config
"""

from typing import Optional
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
# from src.contexts.user_portfolio.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository as UserPortfolioUserCapitalPoolRepository  # 已移除
from src.core.logger.logger import logger


class SqlUserCapitalPoolAdapter(UserCapitalPoolRepository):
    """
    UserCapitalPoolRepository 實作（Adapter）
    
    注意：此 Adapter 目前無法使用，因為 user_portfolio 中的 capital pool 已被移除。
    需要更新 backtest 相關 Use Cases 以使用新的 backtest_capital_config。
    
    TODO: 移除或重構此 Adapter 以使用 backtest_capital_config
    """
    
    def __init__(self, user_portfolio_user_capital_pool_repository=None):
        """
        初始化 UserCapitalPoolAdapter
        
        注意：此方法目前無法正常工作，因為 user_portfolio 中的 capital pool 已被移除。
        
        Args:
            user_portfolio_user_capital_pool_repository: 已不再使用（已移除）
        """
        # self.user_portfolio_user_capital_pool_repository = user_portfolio_user_capital_pool_repository  # 已移除
        raise NotImplementedError(
            "SqlUserCapitalPoolAdapter 已無法使用。"
            "user_portfolio 中的 capital pool 邏輯已被移除。"
            "請更新 backtest 相關 Use Cases 以使用新的 backtest_capital_config。"
        )
    
    def _entity_to_dict(self, capital_pool_entity) -> dict:
        """
        將 UserCapitalPool 實體轉換為字典格式
        
        Args:
            capital_pool_entity: UserCapitalPool 實體（來自 user_portfolio context）
            
        Returns:
            資金池資訊字典，包含：
            - user_capital_pool_id: 資金池 ID
            - user_id: 使用者 ID
            - initial_capital: 初始資金（total_capital）
            - current_capital: 當前資金（total_capital，因為回測中總資金不變）
        """
        return {
            "user_capital_pool_id": capital_pool_entity.pool_id,
            "user_id": capital_pool_entity.user_id,
            "initial_capital": capital_pool_entity.total_capital,
            "current_capital": capital_pool_entity.total_capital  # 回測中總資金不變
        }
    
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
        try:
            # 調用 user_portfolio context 的 repository
            capital_pool = self.user_portfolio_user_capital_pool_repository.find_by_id(user_capital_pool_id)
            
            if capital_pool is None:
                logger.debug(f"SqlUserCapitalPoolAdapter.find_by_id - 未找到資金池 user_capital_pool_id={user_capital_pool_id}")
                return None
            
            result = self._entity_to_dict(capital_pool)
            logger.debug(f"SqlUserCapitalPoolAdapter.find_by_id - 找到資金池 user_capital_pool_id={user_capital_pool_id} initial_capital={result['initial_capital']}")
            return result
            
        except Exception as e:
            logger.error(f"SqlUserCapitalPoolAdapter.find_by_id - 查詢資金池時發生錯誤: {str(e)}")
            raise ValueError(f"查詢資金池失敗: {str(e)}")
    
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
        try:
            # 調用 user_portfolio context 的 repository
            capital_pool = self.user_portfolio_user_capital_pool_repository.find_by_id(user_capital_pool_id)
            
            if capital_pool is None:
                logger.error(f"SqlUserCapitalPoolAdapter.get_available_capital - 資金池不存在 user_capital_pool_id={user_capital_pool_id}")
                raise ValueError(f"資金池不存在: {user_capital_pool_id}")
            
            available_capital = capital_pool.available_capital
            logger.debug(f"SqlUserCapitalPoolAdapter.get_available_capital - 取得可用資金 user_capital_pool_id={user_capital_pool_id} available_capital={available_capital}")
            return available_capital
            
        except ValueError:
            # 重新抛出 ValueError（資金池不存在）
            raise
        except Exception as e:
            logger.error(f"SqlUserCapitalPoolAdapter.get_available_capital - 查詢可用資金時發生錯誤: {str(e)}")
            raise ValueError(f"查詢可用資金失敗: {str(e)}")

