"""
sql_strategy_position_adapter.py - StrategyPositionRepository 實作
使用 SQLAlchemy 實作 StrategyPositionRepository 介面
注意：此為 Adapter，實際持倉資料在 user_portfolio Context 中
"""

from typing import List, Optional, Dict
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.contexts.user_portfolio.domain.repositories.strategy_position_repository import StrategyPositionRepository as UserPortfolioStrategyPositionRepository
from src.core.logger.logger import logger


class SqlStrategyPositionAdapter(StrategyPositionRepository):
    """
    StrategyPositionRepository 實作（Adapter）
    
    實作 backtest context 的 StrategyPositionRepository 介面
    調用 user_portfolio context 的 StrategyPositionRepository 來取得持倉資料
    將 StrategyPosition 實體轉換為 Dict 格式
    """
    
    def __init__(
        self,
        user_portfolio_strategy_position_repository: UserPortfolioStrategyPositionRepository
    ):
        """
        初始化 StrategyPositionAdapter
        
        Args:
            user_portfolio_strategy_position_repository: user_portfolio context 的策略持倉儲存庫
        """
        self.user_portfolio_strategy_position_repository = user_portfolio_strategy_position_repository
    
    def _entity_to_dict(self, position_entity) -> Dict:
        """
        將 StrategyPosition 實體轉換為字典格式
        
        Args:
            position_entity: StrategyPosition 實體（來自 user_portfolio context）
            
        Returns:
            持倉資訊字典，包含：
            - symbol: 股票代碼
            - quantity: 持倉數量
            - avg_price: 平均成本價
        """
        return {
            "symbol": position_entity.symbol,
            "quantity": position_entity.quantity,
            "avg_price": position_entity.avg_price
        }
    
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
        try:
            # 調用 user_portfolio context 的 repository
            positions = self.user_portfolio_strategy_position_repository.find_by_strategy_id(strategy_id)
            
            # 轉換為字典列表（只包含 quantity > 0 的持倉）
            result = [
                self._entity_to_dict(position)
                for position in positions
                if position.quantity > 0  # 只返回有持倉的記錄
            ]
            
            logger.debug(f"SqlStrategyPositionAdapter.find_by_strategy_id - 找到 {len(result)} 個持倉 strategy_id={strategy_id}")
            return result
            
        except Exception as e:
            logger.error(f"SqlStrategyPositionAdapter.find_by_strategy_id - 查詢持倉時發生錯誤: {str(e)}")
            raise ValueError(f"查詢持倉失敗: {str(e)}")
    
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
            持倉資訊字典，如果不存在或持倉數量為 0 則返回 None
            字典包含：
            - symbol: 股票代碼
            - quantity: 持倉數量
            - avg_price: 平均成本價
        """
        try:
            # 調用 user_portfolio context 的 repository
            # 注意：user_portfolio 的接口是 find_by_strategy_and_symbol
            position = self.user_portfolio_strategy_position_repository.find_by_strategy_and_symbol(
                strategy_id=strategy_id,
                symbol=symbol
            )
            
            if position is None or position.quantity <= 0:
                logger.debug(f"SqlStrategyPositionAdapter.find_by_strategy_id_and_symbol - 未找到持倉 strategy_id={strategy_id} symbol={symbol}")
                return None
            
            result = self._entity_to_dict(position)
            logger.debug(f"SqlStrategyPositionAdapter.find_by_strategy_id_and_symbol - 找到持倉 strategy_id={strategy_id} symbol={symbol} quantity={result['quantity']}")
            return result
            
        except Exception as e:
            logger.error(f"SqlStrategyPositionAdapter.find_by_strategy_id_and_symbol - 查詢持倉時發生錯誤: {str(e)}")
            raise ValueError(f"查詢持倉失敗: {str(e)}")

