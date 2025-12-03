"""
factories.py - Alert Domain 測試資料工廠
提供建立測試資料的工廠方法
"""

from datetime import datetime
from typing import Optional, List

from src.contexts.alert.domain.entities.monitor_config import MonitorConfig
from src.contexts.alert.domain.entities.strategy_monitor_task import StrategyMonitorTask
from src.contexts.alert.domain.entities.strategy_signal import StrategySignal
from src.contexts.alert.domain.entities.alert_log import AlertLog
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType, SignalTypeEnum
from src.contexts.alert.domain.entities.value_objects.execution_frequency import ExecutionFrequency
from src.contexts.alert.domain.entities.value_objects.alert_notification_message import AlertNotificationMessage


class MonitorConfigFactory:
    """MonitorConfig 測試資料工廠"""
    
    @staticmethod
    def create(
        user_id: str = "user-001",
        strategy_id: str = "strategy-001",
        execution_frequency: Optional[ExecutionFrequency] = None,
        symbols: Optional[List[str]] = None,
        stock_pool_id: Optional[str] = None,
        monitor_config_id: Optional[str] = None
    ) -> MonitorConfig:
        """建立測試用的 MonitorConfig"""
        if execution_frequency is None:
            execution_frequency = ExecutionFrequency.create("0 * * * *")
        
        return MonitorConfig.create(
            user_id=user_id,
            strategy_id=strategy_id,
            execution_frequency=execution_frequency,
            symbols=symbols,
            stock_pool_id=stock_pool_id,
            monitor_config_id=monitor_config_id
        )
    
    @staticmethod
    def create_with_symbols(
        user_id: str = "user-001",
        strategy_id: str = "strategy-001",
        symbols: List[str] = None,
        monitor_config_id: Optional[str] = None
    ) -> MonitorConfig:
        """建立使用 symbols 的 MonitorConfig"""
        if symbols is None:
            symbols = ["AAPL", "MSFT", "GOOGL"]
        
        return MonitorConfigFactory.create(
            user_id=user_id,
            strategy_id=strategy_id,
            symbols=symbols,
            monitor_config_id=monitor_config_id
        )
    
    @staticmethod
    def create_with_stock_pool(
        user_id: str = "user-001",
        strategy_id: str = "strategy-001",
        stock_pool_id: str = "pool-001",
        monitor_config_id: Optional[str] = None
    ) -> MonitorConfig:
        """建立使用股票池的 MonitorConfig"""
        return MonitorConfigFactory.create(
            user_id=user_id,
            strategy_id=strategy_id,
            stock_pool_id=stock_pool_id,
            monitor_config_id=monitor_config_id
        )


class StrategyMonitorTaskFactory:
    """StrategyMonitorTask 測試資料工廠"""
    
    @staticmethod
    def create(
        monitor_config_id: str = "monitor-config-001",
        task_id: Optional[str] = None,
        last_executed_at: Optional[datetime] = None
    ) -> StrategyMonitorTask:
        """建立測試用的 StrategyMonitorTask"""
        task = StrategyMonitorTask.create(
            monitor_config_id=monitor_config_id,
            task_id=task_id
        )
        
        if last_executed_at is not None:
            task.last_executed_at = last_executed_at
        
        return task


class StrategySignalFactory:
    """StrategySignal 測試資料工廠"""
    
    @staticmethod
    def create(
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        signal_type: Optional[SignalType] = None,
        timestamp: Optional[datetime] = None
    ) -> StrategySignal:
        """建立測試用的 StrategySignal"""
        if signal_type is None:
            signal_type = SignalType.create("BUY")
        
        return StrategySignal.create(
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=signal_type,
            timestamp=timestamp
        )
    
    @staticmethod
    def create_buy_signal(
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        timestamp: Optional[datetime] = None
    ) -> StrategySignal:
        """建立買入訊號"""
        return StrategySignalFactory.create(
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=SignalType.create("BUY"),
            timestamp=timestamp
        )
    
    @staticmethod
    def create_sell_signal(
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        timestamp: Optional[datetime] = None
    ) -> StrategySignal:
        """建立賣出訊號"""
        return StrategySignalFactory.create(
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=SignalType.create("SELL"),
            timestamp=timestamp
        )


class AlertLogFactory:
    """AlertLog 測試資料工廠"""
    
    @staticmethod
    def create(
        monitor_config_id: str = "monitor-config-001",
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        signal_type: Optional[SignalType] = None,
        price: float = 150.0,
        timestamp: Optional[datetime] = None,
        alert_id: Optional[str] = None
    ) -> AlertLog:
        """建立測試用的 AlertLog"""
        if signal_type is None:
            signal_type = SignalType.create("BUY")
        
        return AlertLog.create(
            monitor_config_id=monitor_config_id,
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=signal_type,
            price=price,
            timestamp=timestamp,
            alert_id=alert_id
        )
    
    @staticmethod
    def create_buy_alert(
        monitor_config_id: str = "monitor-config-001",
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        price: float = 150.0,
        timestamp: Optional[datetime] = None
    ) -> AlertLog:
        """建立買入警報"""
        return AlertLogFactory.create(
            monitor_config_id=monitor_config_id,
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=SignalType.create("BUY"),
            price=price,
            timestamp=timestamp
        )
    
    @staticmethod
    def create_sell_alert(
        monitor_config_id: str = "monitor-config-001",
        strategy_id: str = "strategy-001",
        symbol: str = "AAPL",
        price: float = 150.0,
        timestamp: Optional[datetime] = None
    ) -> AlertLog:
        """建立賣出警報"""
        return AlertLogFactory.create(
            monitor_config_id=monitor_config_id,
            strategy_id=strategy_id,
            symbol=symbol,
            signal_type=SignalType.create("SELL"),
            price=price,
            timestamp=timestamp
        )


