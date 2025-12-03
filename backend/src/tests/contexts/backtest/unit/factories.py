"""
factories.py - Backtest Domain 測試資料工廠
提供建立測試資料的工廠方法
"""

from datetime import date, datetime
from typing import Optional

from src.contexts.backtest.domain.entities.backtest_task import BacktestTask
from src.contexts.backtest.domain.entities.position_snapshot import PositionSnapshot
from src.contexts.backtest.domain.entities.trade_record import TradeRecord
from src.contexts.backtest.domain.entities.equity_curve_point import EquityCurvePoint
from src.contexts.backtest.domain.entities.backtest_result import BacktestResult
from src.contexts.backtest.domain.entities.backtest_history import BacktestHistory
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction, TradeActionEnum
from src.contexts.backtest.domain.entities.value_objects.order_request import OrderRequest


class BacktestTaskFactory:
    """BacktestTask 測試資料工廠"""
    
    @staticmethod
    def create(
        strategy_id: str = "strategy-001",
        user_capital_pool_id: str = "pool-001",
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        backtest_id: Optional[str] = None
    ) -> BacktestTask:
        """建立測試用的 BacktestTask"""
        if start_date is None:
            start_date = date(2024, 1, 1)
        if end_date is None:
            end_date = date(2024, 12, 31)
        
        return BacktestTask.create(
            strategy_id=strategy_id,
            user_capital_pool_id=user_capital_pool_id,
            start_date=start_date,
            end_date=end_date,
            backtest_id=backtest_id
        )


class PositionSnapshotFactory:
    """PositionSnapshot 測試資料工廠"""
    
    @staticmethod
    def create(
        backtest_id: str = "backtest-001",
        symbol: str = "AAPL",
        snapshot_date: Optional[date] = None,
        quantity: float = 100.0,
        avg_price: float = 150.0,
        value: Optional[float] = None
    ) -> PositionSnapshot:
        """建立測試用的 PositionSnapshot"""
        if snapshot_date is None:
            snapshot_date = date(2024, 1, 15)
        
        return PositionSnapshot.create(
            backtest_id=backtest_id,
            symbol=symbol,
            date=snapshot_date,
            quantity=quantity,
            avg_price=avg_price,
            value=value
        )


class TradeRecordFactory:
    """TradeRecord 測試資料工廠"""
    
    @staticmethod
    def create(
        backtest_id: str = "backtest-001",
        symbol: str = "AAPL",
        trade_date: Optional[date] = None,
        action: Optional[TradeAction] = None,
        price: float = 150.0,
        quantity: float = 10.0,
        fee: float = 0.0
    ) -> TradeRecord:
        """建立測試用的 TradeRecord"""
        if trade_date is None:
            trade_date = date(2024, 1, 15)
        if action is None:
            action = TradeAction.create("BUY")
        
        return TradeRecord.create(
            backtest_id=backtest_id,
            symbol=symbol,
            date=trade_date,
            action=action,
            price=price,
            quantity=quantity,
            fee=fee
        )
    
    @staticmethod
    def create_buy(
        backtest_id: str = "backtest-001",
        symbol: str = "AAPL",
        price: float = 150.0,
        quantity: float = 10.0
    ) -> TradeRecord:
        """建立買入交易紀錄"""
        return TradeRecordFactory.create(
            backtest_id=backtest_id,
            symbol=symbol,
            action=TradeAction.create("BUY"),
            price=price,
            quantity=quantity
        )
    
    @staticmethod
    def create_sell(
        backtest_id: str = "backtest-001",
        symbol: str = "AAPL",
        price: float = 160.0,
        quantity: float = 10.0
    ) -> TradeRecord:
        """建立賣出交易紀錄"""
        return TradeRecordFactory.create(
            backtest_id=backtest_id,
            symbol=symbol,
            action=TradeAction.create("SELL"),
            price=price,
            quantity=quantity
        )


class EquityCurvePointFactory:
    """EquityCurvePoint 測試資料工廠"""
    
    @staticmethod
    def create(
        backtest_id: str = "backtest-001",
        curve_date: Optional[date] = None,
        equity: float = 100000.0,
        drawdown: float = 0.0
    ) -> EquityCurvePoint:
        """建立測試用的 EquityCurvePoint"""
        if curve_date is None:
            curve_date = date(2024, 1, 15)
        
        return EquityCurvePoint.create(
            backtest_id=backtest_id,
            date=curve_date,
            equity=equity,
            drawdown=drawdown
        )


class BacktestResultFactory:
    """BacktestResult 測試資料工廠"""
    
    @staticmethod
    def create(
        backtest_id: str = "backtest-001",
        win_rate: float = 0.6,
        max_drawdown: float = 0.1,
        total_return: float = 0.15
    ) -> BacktestResult:
        """建立測試用的 BacktestResult"""
        return BacktestResult.create(
            backtest_id=backtest_id,
            win_rate=win_rate,
            max_drawdown=max_drawdown,
            total_return=total_return
        )


class BacktestHistoryFactory:
    """BacktestHistory 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        strategy_id: str = "strategy-001",
        backtest_id: str = "backtest-001",
        summary: Optional[dict] = None,
        executed_at: Optional[datetime] = None,
        backtest_record_id: Optional[str] = None
    ) -> BacktestHistory:
        """建立測試用的 BacktestHistory"""
        if summary is None:
            summary = {
                "win_rate": 0.6,
                "max_drawdown": 0.1,
                "total_return": 0.15
            }
        
        return BacktestHistory.create(
            user_id=user_id,
            strategy_id=strategy_id,
            backtest_id=backtest_id,
            summary=summary,
            executed_at=executed_at,
            backtest_record_id=backtest_record_id
        )

