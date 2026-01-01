"""
market_data_adapter.py - Alert context MarketDataService 實作
使用 market_data context 的 Kline repository 取得最新收盤價
"""

from typing import Optional
from datetime import date

from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
from src.core.logger.logger import logger


class MarketDataService:
    """介面定義在 alert use cases 中的占位，這裡直接實作 get_current_price"""

    def get_current_price(self, symbol: str) -> float:
        raise NotImplementedError


class AlertMarketDataAdapter(MarketDataService):
    def __init__(self, kline_repository: Optional[SqlKlineRepository] = None):
        self.kline_repository = kline_repository or SqlKlineRepository()

    def get_current_price(self, symbol: str) -> float:
        try:
            klines = self.kline_repository.find_latest_by_symbol(symbol, limit=1)
            if not klines:
                raise ValueError(f"找不到 {symbol} 的任何 K 線資料")
            price = klines[0].close
            if price is None or price <= 0:
                raise ValueError(f"{symbol} 最新收盤價無效: {price}")
            logger.debug(f"AlertMarketDataAdapter.get_current_price - {symbol} 最新收盤價 {price}")
            return price
        except Exception as e:
            logger.error(f"AlertMarketDataAdapter.get_current_price - 取得 {symbol} 價格失敗: {e}")
            raise

