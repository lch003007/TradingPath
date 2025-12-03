"""
factories.py - Screening Domain 測試資料工廠
提供建立測試資料的工廠方法
"""

from datetime import datetime
from typing import List, Optional, Dict, Any

from src.contexts.screening.domain.entities.user_stock_pool import UserStockPool
from src.contexts.screening.domain.entities.stock_selection_result import StockSelectionResult
from src.contexts.screening.domain.entities.value_objects.selection_type import SelectionType
from src.contexts.screening.domain.entities.value_objects.quick_selection_criteria import QuickSelectionCriteria
from src.contexts.screening.domain.entities.value_objects.strategy_selection_criteria import StrategySelectionCriteria
from src.contexts.screening.domain.entities.value_objects.user_stock_pool_application_policy import UserStockPoolApplicationPolicy


class UserStockPoolFactory:
    """UserStockPool 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        name: str = "測試使用者股票池",
        symbols: Optional[List[str]] = None,
        pool_id: Optional[str] = None
    ) -> UserStockPool:
        """建立測試用的 UserStockPool"""
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return UserStockPool.create(
            user_id=user_id,
            name=name,
            symbols=symbols,
            pool_id=pool_id
        )
    
    @staticmethod
    def create_empty(user_id: str = "user-001", pool_id: Optional[str] = None) -> UserStockPool:
        """建立空的 UserStockPool"""
        return UserStockPool.create(
            user_id=user_id,
            name="空股票池",
            symbols=[],
            pool_id=pool_id
        )
    
    @staticmethod
    def create_with_symbols(
        user_id: str,
        symbols: List[str],
        pool_id: Optional[str] = None
    ) -> UserStockPool:
        """建立包含指定股票的 UserStockPool"""
        return UserStockPool.create(
            user_id=user_id,
            name="自訂股票池",
            symbols=symbols,
            pool_id=pool_id
        )


class StockSelectionResultFactory:
    """StockSelectionResult 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        selection_type: Optional[SelectionType] = None,
        symbols: Optional[List[str]] = None,
        selection_id: Optional[str] = None,
        generated_at: Optional[datetime] = None
    ) -> StockSelectionResult:
        """建立測試用的 StockSelectionResult"""
        if selection_type is None:
            selection_type = SelectionType.quick()
        
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return StockSelectionResult.create(
            user_id=user_id,
            type=selection_type,
            symbols=symbols,
            selection_id=selection_id,
            generated_at=generated_at
        )
    
    @staticmethod
    def create_quick(
        user_id: str = "user-001",
        symbols: Optional[List[str]] = None,
        selection_id: Optional[str] = None
    ) -> StockSelectionResult:
        """建立快速選股結果"""
        return StockSelectionResultFactory.create(
            user_id=user_id,
            selection_type=SelectionType.quick(),
            symbols=symbols,
            selection_id=selection_id
        )
    
    @staticmethod
    def create_strategy(
        user_id: str = "user-001",
        symbols: Optional[List[str]] = None,
        selection_id: Optional[str] = None
    ) -> StockSelectionResult:
        """建立策略選股結果"""
        return StockSelectionResultFactory.create(
            user_id=user_id,
            selection_type=SelectionType.strategy(),
            symbols=symbols,
            selection_id=selection_id
        )


class SelectionTypeFactory:
    """SelectionType 測試資料工廠"""
    
    @staticmethod
    def create_quick() -> SelectionType:
        """建立快速選股類型"""
        return SelectionType.quick()
    
    @staticmethod
    def create_strategy() -> SelectionType:
        """建立策略選股類型"""
        return SelectionType.strategy()
    
    @staticmethod
    def create_smart() -> SelectionType:
        """建立智能選股類型"""
        return SelectionType.smart()
    
    @staticmethod
    def create_ai() -> SelectionType:
        """建立 AI 選股類型"""
        return SelectionType.ai()


class QuickSelectionCriteriaFactory:
    """QuickSelectionCriteria 測試資料工廠"""
    
    @staticmethod
    def create(filters: Optional[Dict[str, Any]] = None) -> QuickSelectionCriteria:
        """建立測試用的 QuickSelectionCriteria"""
        if filters is None:
            filters = {
                "min_price": 10.0,
                "max_price": 100.0,
                "min_volume": 1000000
            }
        
        return QuickSelectionCriteria.create(filters=filters)


class StrategySelectionCriteriaFactory:
    """StrategySelectionCriteria 測試資料工廠"""
    
    @staticmethod
    def create(
        strategy_id: str = "strategy-001",
        parameters: Optional[Dict[str, Any]] = None
    ) -> StrategySelectionCriteria:
        """建立測試用的 StrategySelectionCriteria"""
        if parameters is None:
            parameters = {
                "min_score": 0.7,
                "max_positions": 10
            }
        
        return StrategySelectionCriteria.create(
            strategy_id=strategy_id,
            parameters=parameters
        )


class UserStockPoolApplicationPolicyFactory:
    """UserStockPoolApplicationPolicy 測試資料工廠"""
    
    @staticmethod
    def create_intersection(description: Optional[str] = None) -> UserStockPoolApplicationPolicy:
        """建立交集模式策略"""
        return UserStockPoolApplicationPolicy.intersection(description)
    
    @staticmethod
    def create_filter(description: Optional[str] = None) -> UserStockPoolApplicationPolicy:
        """建立過濾模式策略"""
        return UserStockPoolApplicationPolicy.filter(description)
    
    @staticmethod
    def create_priority(description: Optional[str] = None) -> UserStockPoolApplicationPolicy:
        """建立優先模式策略"""
        return UserStockPoolApplicationPolicy.priority(description)


