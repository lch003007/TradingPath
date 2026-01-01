"""
strategy_evaluation_adapter.py - Alert StrategyEvaluationService 實作
利用 Backtest StrategyLanguageAdapter 來判斷 BUY/SELL 訊號
"""

from datetime import datetime, date
from typing import Optional

from src.contexts.alert.app.services.use_cases.evaluate_buy_signal_use_case import StrategyEvaluationService
from src.contexts.alert.domain.entities.strategy_signal import StrategySignal
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.contexts.alert.infra.adapters.market_data_adapter import AlertMarketDataAdapter

from src.contexts.backtest.infra.adapters.strategy_language_adapter import StrategyLanguageAdapter
from src.contexts.indicator_engine.app.services.use_cases.calculate_technical_indicator_use_case import CalculateTechnicalIndicatorUseCase
from src.contexts.indicator_engine.infra.repositories.indicator_repository_impl import SqlIndicatorRepository
from src.contexts.indicator_engine.infra.repositories.indicator_cache_repository_impl import InMemoryIndicatorCacheRepository
from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
from src.contexts.market_data.infra.repositories.stock_repository_impl import SqlStockRepository
from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
from src.contexts.strategy_language.infra.repositories.condition_repository_impl import SqlConditionRepository
from src.contexts.strategy_language.infra.repositories.logic_tree_repository_impl import SqlLogicTreeRepository
from src.contexts.backtest.infra.adapters.market_data_adapter import MarketDataAdapter as BacktestMarketDataAdapter
from src.core.logger.logger import logger


class AlertStrategyEvaluationAdapter(StrategyEvaluationService):
    """
    以當日日期跑 Backtest StrategyLanguageAdapter.evaluate，轉換成 StrategySignal。
    """

    def __init__(
        self,
        strategy_language_adapter: Optional[StrategyLanguageAdapter] = None,
        market_data_adapter: Optional[AlertMarketDataAdapter] = None,
    ):
        self.alert_market_data = market_data_adapter or AlertMarketDataAdapter()

        if strategy_language_adapter:
            self.strategy_language_adapter = strategy_language_adapter
        else:
            # 建立 Backtest StrategyLanguageAdapter 所需依賴
            indicator_repo = SqlIndicatorRepository()
            indicator_cache_repo = InMemoryIndicatorCacheRepository()
            kline_repo = SqlKlineRepository()
            stock_repo = SqlStockRepository()
            calculate_indicator_use_case = CalculateTechnicalIndicatorUseCase(
                indicator_repository=indicator_repo,
                indicator_cache_repository=indicator_cache_repo,
                kline_repository=kline_repo
            )
            market_data_service = BacktestMarketDataAdapter(
                kline_repository=kline_repo,
                stock_repository=stock_repo
            )
            strategy_repo = SqlStrategyRepository()
            condition_repo = SqlConditionRepository()
            logic_tree_repo = SqlLogicTreeRepository()
            self.strategy_language_adapter = StrategyLanguageAdapter(
                calculate_indicator_use_case=calculate_indicator_use_case,
                market_data_service=market_data_service,
                strategy_repository=strategy_repo,
                condition_repository=condition_repo,
                logic_tree_repository=logic_tree_repo,
                strategy_position_repository=None,  # 監控不查持倉
            )

    def _evaluate(self, strategy_id: int, symbol: str, signal_type: SignalType) -> Optional[StrategySignal]:
        today = date.today()
        result = self.strategy_language_adapter.evaluate(strategy_id=strategy_id, symbol=symbol, date=today)
        if result.get("signal") and result["signal"].upper() == signal_type.value:
            price = self.alert_market_data.get_current_price(symbol)
            return StrategySignal.create(
                strategy_id=strategy_id,
                symbol=symbol,
                signal_type=signal_type,
                timestamp=datetime.utcnow()
            )
        return None

    def evaluate_buy_signal(self, strategy_id: int, symbol: str) -> Optional[StrategySignal]:
        return self._evaluate(strategy_id, symbol, SignalType.BUY)

    def evaluate_sell_signal(self, strategy_id: int, symbol: str) -> Optional[StrategySignal]:
        return self._evaluate(strategy_id, symbol, SignalType.SELL)

