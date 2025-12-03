"""
MarketData DTOs
市場資料資料傳輸物件
"""

from .initialize_stock_list_dto import InitializeStockListInputDTO, InitializeStockListOutputDTO
from .initialize_historical_klines_dto import InitializeHistoricalKlinesInputDTO, InitializeHistoricalKlinesOutputDTO
from .initialize_historical_fundamentals_dto import InitializeHistoricalFundamentalsInputDTO, InitializeHistoricalFundamentalsOutputDTO
from .sync_daily_klines_dto import SyncDailyKlinesInputDTO, SyncDailyKlinesOutputDTO
from .sync_daily_fundamentals_dto import SyncDailyFundamentalsInputDTO, SyncDailyFundamentalsOutputDTO
from .detect_new_market_stocks_dto import DetectNewMarketStocksInputDTO, DetectNewMarketStocksOutputDTO
from .backfill_new_stock_historical_data_dto import BackfillNewStockHistoricalDataInputDTO, BackfillNewStockHistoricalDataOutputDTO

__all__ = [
    "InitializeStockListInputDTO",
    "InitializeStockListOutputDTO",
    "InitializeHistoricalKlinesInputDTO",
    "InitializeHistoricalKlinesOutputDTO",
    "InitializeHistoricalFundamentalsInputDTO",
    "InitializeHistoricalFundamentalsOutputDTO",
    "SyncDailyKlinesInputDTO",
    "SyncDailyKlinesOutputDTO",
    "SyncDailyFundamentalsInputDTO",
    "SyncDailyFundamentalsOutputDTO",
    "DetectNewMarketStocksInputDTO",
    "DetectNewMarketStocksOutputDTO",
    "BackfillNewStockHistoricalDataInputDTO",
    "BackfillNewStockHistoricalDataOutputDTO",
]




