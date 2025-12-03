"""
MarketData Application Layer
市場資料應用層
"""

from .dtos import (
    InitializeStockListInputDTO,
    InitializeStockListOutputDTO,
    InitializeHistoricalKlinesInputDTO,
    InitializeHistoricalKlinesOutputDTO,
    InitializeHistoricalFundamentalsInputDTO,
    InitializeHistoricalFundamentalsOutputDTO,
    SyncDailyKlinesInputDTO,
    SyncDailyKlinesOutputDTO,
    SyncDailyFundamentalsInputDTO,
    SyncDailyFundamentalsOutputDTO,
    DetectNewMarketStocksInputDTO,
    DetectNewMarketStocksOutputDTO,
    BackfillNewStockHistoricalDataInputDTO,
    BackfillNewStockHistoricalDataOutputDTO,
)

from .services.use_cases import (
    InitializeStockListUseCase,
    InitializeHistoricalKlinesUseCase,
    InitializeHistoricalFundamentalsUseCase,
    SyncDailyKlinesUseCase,
    SyncDailyFundamentalsUseCase,
    DetectNewMarketStocksUseCase,
    BackfillNewStockHistoricalDataUseCase,
)

from .errors import (
    MarketDataSyncError,
    StockInitializationError,
    KlineSyncError,
    FundamentalSyncError,
)

__all__ = [
    # DTOs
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
    
    # Use Cases
    "InitializeStockListUseCase",
    "InitializeHistoricalKlinesUseCase",
    "InitializeHistoricalFundamentalsUseCase",
    "SyncDailyKlinesUseCase",
    "SyncDailyFundamentalsUseCase",
    "DetectNewMarketStocksUseCase",
    "BackfillNewStockHistoricalDataUseCase",
    
    # Errors
    "MarketDataSyncError",
    "StockInitializationError",
    "KlineSyncError",
    "FundamentalSyncError",
]
