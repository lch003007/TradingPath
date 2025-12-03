"""
sql_strategy_position_adapter.py - StrategyPositionRepository 實作
使用 SQLAlchemy 實作 StrategyPositionRepository 介面
注意：此為 Adapter，實際持倉資料可能在其他 Context 中
"""

from typing import List, Optional, Dict
from src.core.db.connection import get_session
from src.contexts.backtest.domain.repositories.strategy_position_repository import StrategyPositionRepository
from src.core.logger.logger import logger


class SqlStrategyPositionAdapter(StrategyPositionRepository):
    """
    StrategyPositionRepository 實作（Adapter）
    
    實作 StrategyPositionRepository 介面
    注意：實際的持倉資料可能在其他 Context 中定義
    此處僅提供介面實作，實際調用邏輯需要在 Application 層完成依賴注入
    """
    
    def __init__(self):
        """初始化 StrategyPositionAdapter"""
        # 注意：實際實作時需要注入其他 Context 的 Use Case Service
        # 這裡先提供基本結構，實際調用邏輯需要在 Application 層完成依賴注入
        pass
    
    def find_by_strategy_id(self, strategy_id: str) -> List[Dict]:
        """
        根據策略 ID 查詢持倉列表
        
        Args:
            strategy_id: 策略 ID
            
        Returns:
            持倉資訊字典列表
            每個字典應包含至少以下欄位：
            - symbol: 股票代碼
            - quantity: 持倉數量
            - avg_price: 平均成本價
        """
        # TODO: 實際實作時需要調用其他 Context 的 Use Case Service
        # 例如：
        # from src.contexts.portfolio.app import GetStrategyPositionsUseCase
        # use_case = GetStrategyPositionsUseCase(...)
        # result = use_case.execute(...)
        # 然後將結果轉換為字典列表格式
        
        logger.info(f"Getting positions for strategy_id={strategy_id}")
        
        # 暫時返回空列表，實際實作時需要調用其他 Context 的服務
        raise NotImplementedError("SqlStrategyPositionAdapter.find_by_strategy_id is not yet implemented. "
                                "Please inject PortfolioContext's Use Case Service in Application layer.")
    
    def find_by_strategy_id_and_symbol(
        self,
        strategy_id: str,
        symbol: str
    ) -> Optional[Dict]:
        """
        根據策略 ID 和股票代碼查詢持倉
        
        Args:
            strategy_id: 策略 ID
            symbol: 股票代碼
            
        Returns:
            持倉資訊字典，如果不存在則返回 None
        """
        # TODO: 實際實作時需要調用其他 Context 的 Use Case Service
        # 例如：
        # from src.contexts.portfolio.app import GetStrategyPositionUseCase
        # use_case = GetStrategyPositionUseCase(...)
        # result = use_case.execute(...)
        # 然後將結果轉換為字典格式
        
        logger.info(f"Getting position for strategy_id={strategy_id}, symbol={symbol}")
        
        # 暫時返回 None，實際實作時需要調用其他 Context 的服務
        raise NotImplementedError("SqlStrategyPositionAdapter.find_by_strategy_id_and_symbol is not yet implemented. "
                                "Please inject PortfolioContext's Use Case Service in Application layer.")

