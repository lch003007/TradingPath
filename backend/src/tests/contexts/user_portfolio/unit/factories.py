"""
factories.py - UserPortfolio Domain 測試資料工廠
提供建立測試資料的工廠方法
"""

from datetime import datetime
from typing import Optional

from src.contexts.user_portfolio.domain.entities.user_capital_pool import UserCapitalPool
from src.contexts.user_portfolio.domain.entities.strategy_position import StrategyPosition
from src.contexts.user_portfolio.domain.entities.value_objects.position_snapshot import PositionSnapshot


class UserCapitalPoolFactory:
    """UserCapitalPool 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        total_capital: float = 100000.0,
        pool_id: Optional[str] = None
    ) -> UserCapitalPool:
        """建立測試用的 UserCapitalPool"""
        return UserCapitalPool.create(
            user_id=user_id,
            total_capital=total_capital,
            pool_id=pool_id
        )
    
    @staticmethod
    def create_empty(user_id: str = "user-001", pool_id: Optional[str] = None) -> UserCapitalPool:
        """建立空的 UserCapitalPool（總資金為 0）"""
        return UserCapitalPool.create(
            user_id=user_id,
            total_capital=0.0,
            pool_id=pool_id
        )
    
    @staticmethod
    def create_with_used_capital(
        user_id: str = "user-001",
        total_capital: float = 100000.0,
        used_capital: float = 50000.0,
        pool_id: Optional[str] = None
    ) -> UserCapitalPool:
        """建立包含已用資金的 UserCapitalPool"""
        pool = UserCapitalPool.create(
            user_id=user_id,
            total_capital=total_capital,
            pool_id=pool_id
        )
        # 手動設置已用資金（用於測試）
        pool.used_capital = used_capital
        pool.available_capital = total_capital - used_capital
        return pool


class StrategyPositionFactory:
    """StrategyPosition 測試資料工廠"""
    
    @staticmethod
    def create(
        strategy_id: str = "strategy-001",
        user_id: str = "user-001",
        symbol: str = "AAPL",
        quantity: float = 100.0,
        avg_price: float = 150.0,
        position_id: Optional[str] = None
    ) -> StrategyPosition:
        """建立測試用的 StrategyPosition"""
        return StrategyPosition.create(
            strategy_id=strategy_id,
            user_id=user_id,
            symbol=symbol,
            quantity=quantity,
            avg_price=avg_price,
            position_id=position_id
        )
    
    @staticmethod
    def create_empty(
        strategy_id: str = "strategy-001",
        user_id: str = "user-001",
        symbol: str = "AAPL",
        position_id: Optional[str] = None
    ) -> StrategyPosition:
        """建立空的 StrategyPosition（數量為 0）"""
        return StrategyPosition.create(
            strategy_id=strategy_id,
            user_id=user_id,
            symbol=symbol,
            quantity=0.0,
            avg_price=150.0,
            position_id=position_id
        )


class PositionSnapshotFactory:
    """PositionSnapshot 測試資料工廠"""
    
    @staticmethod
    def create(
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        quantity: float = 100.0,
        avg_price: float = 150.0,
        value: Optional[float] = None,
        fetched_at: Optional[datetime] = None
    ) -> PositionSnapshot:
        """建立測試用的 PositionSnapshot"""
        return PositionSnapshot.create(
            strategy_id=strategy_id,
            symbol=symbol,
            quantity=quantity,
            avg_price=avg_price,
            value=value,
            fetched_at=fetched_at
        )
    
    @staticmethod
    def create_empty(
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        fetched_at: Optional[datetime] = None
    ) -> PositionSnapshot:
        """建立空的 PositionSnapshot（數量為 0）"""
        return PositionSnapshot.create(
            strategy_id=strategy_id,
            symbol=symbol,
            quantity=0.0,
            avg_price=150.0,
            value=0.0,
            fetched_at=fetched_at
        )


