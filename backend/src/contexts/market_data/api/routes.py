"""
routes.py - MarketData API Routes
提供 MarketData Context 的 API 端點
"""

import asyncio
from fastapi import APIRouter, Request, Depends

from src.contexts.market_data.app import (
    InitializeStockListUseCase,
    InitializeHistoricalKlinesUseCase,
    InitializeHistoricalFundamentalsUseCase,
    SyncDailyKlinesUseCase,
    SyncDailyFundamentalsUseCase,
    DetectNewMarketStocksUseCase,
    BackfillNewStockHistoricalDataUseCase,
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
from src.contexts.market_data.infra.repositories.stock_repository_impl import SqlStockRepository
from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
from src.contexts.market_data.infra.repositories.fundamental_repository_impl import SqlFundamentalRepository
from src.contexts.market_data.infra.repositories.tiingo_market_data_source import TiingoMarketDataSource
from src.contexts.market_data.infra.repositories.stock_update_history_repository_impl import SqlStockUpdateHistoryRepository
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/market-data",
    tags=["市場資料管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_stock_repository() -> SqlStockRepository:
    """取得 Stock Repository 依賴"""
    return SqlStockRepository()


def get_kline_repository() -> SqlKlineRepository:
    """取得 Kline Repository 依賴"""
    return SqlKlineRepository()


def get_fundamental_repository() -> SqlFundamentalRepository:
    """取得 Fundamental Repository 依賴"""
    return SqlFundamentalRepository()


def get_stock_update_history_repository() -> SqlStockUpdateHistoryRepository:
    """取得 StockUpdateHistory Repository 依賴"""
    return SqlStockUpdateHistoryRepository()


def get_market_data_source() -> TiingoMarketDataSource:
    """取得 Market Data Source 依賴"""
    return TiingoMarketDataSource()


def get_initialize_stock_list_use_case(
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source),
    stock_repository: SqlStockRepository = Depends(get_stock_repository)
) -> InitializeStockListUseCase:
    """取得 Initialize Stock List Use Case 依賴"""
    return InitializeStockListUseCase(
        market_data_source=market_data_source,
        stock_repository=stock_repository
    )


def get_initialize_historical_klines_use_case(
    stock_repository: SqlStockRepository = Depends(get_stock_repository),
    kline_repository: SqlKlineRepository = Depends(get_kline_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> InitializeHistoricalKlinesUseCase:
    """取得 Initialize Historical Klines Use Case 依賴"""
    return InitializeHistoricalKlinesUseCase(
        stock_repository=stock_repository,
        kline_repository=kline_repository,
        market_data_source=market_data_source
    )


def get_initialize_historical_fundamentals_use_case(
    stock_repository: SqlStockRepository = Depends(get_stock_repository),
    fundamental_repository: SqlFundamentalRepository = Depends(get_fundamental_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> InitializeHistoricalFundamentalsUseCase:
    """取得 Initialize Historical Fundamentals Use Case 依賴"""
    return InitializeHistoricalFundamentalsUseCase(
        stock_repository=stock_repository,
        fundamental_repository=fundamental_repository,
        market_data_source=market_data_source
    )


def get_sync_daily_klines_use_case(
    stock_repository: SqlStockRepository = Depends(get_stock_repository),
    kline_repository: SqlKlineRepository = Depends(get_kline_repository),
    stock_update_history_repository: SqlStockUpdateHistoryRepository = Depends(get_stock_update_history_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> SyncDailyKlinesUseCase:
    """取得 Sync Daily Klines Use Case 依賴"""
    return SyncDailyKlinesUseCase(
        stock_repository=stock_repository,
        kline_repository=kline_repository,
        stock_update_history_repository=stock_update_history_repository,
        market_data_source=market_data_source
    )


def get_sync_daily_fundamentals_use_case(
    stock_repository: SqlStockRepository = Depends(get_stock_repository),
    fundamental_repository: SqlFundamentalRepository = Depends(get_fundamental_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> SyncDailyFundamentalsUseCase:
    """取得 Sync Daily Fundamentals Use Case 依賴"""
    return SyncDailyFundamentalsUseCase(
        stock_repository=stock_repository,
        fundamental_repository=fundamental_repository,
        market_data_source=market_data_source
    )


def get_detect_new_market_stocks_use_case(
    stock_repository: SqlStockRepository = Depends(get_stock_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> DetectNewMarketStocksUseCase:
    """取得 Detect New Market Stocks Use Case 依賴"""
    return DetectNewMarketStocksUseCase(
        stock_repository=stock_repository,
        market_data_source=market_data_source
    )


def get_backfill_new_stock_historical_data_use_case(
    kline_repository: SqlKlineRepository = Depends(get_kline_repository),
    fundamental_repository: SqlFundamentalRepository = Depends(get_fundamental_repository),
    market_data_source: TiingoMarketDataSource = Depends(get_market_data_source)
) -> BackfillNewStockHistoricalDataUseCase:
    """取得 Backfill New Stock Historical Data Use Case 依賴"""
    return BackfillNewStockHistoricalDataUseCase(
        kline_repository=kline_repository,
        fundamental_repository=fundamental_repository,
        market_data_source=market_data_source
    )


@router.post(
    "/stock-lists/init-jobs",
    summary="初始化股票清單",
    description="從市場資料來源取得全部股票清單並寫入資料庫",
    response_description="初始化成功後返回股票總數",
    responses=combine_responses(
        success_response(
            {"success": True, "total_stocks": 100},
            "初始化成功"
        ),
        error_response(500, "StockInitializationError", "Stock initialization failed", "股票初始化失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def initialize_stock_list(
    request: Request,
    input_dto: InitializeStockListInputDTO,
    use_case: InitializeStockListUseCase = Depends(get_initialize_stock_list_use_case)
):
    """
    初始化股票清單
    
    從市場資料來源（Tiingo）取得全部股票清單，建立 Stock entity 並寫入資料庫。
    此操作會從外部 API 同步股票基本資訊。
    """
    try:
        logger.api_info("POST", "/market-data/stock-lists/init-jobs")
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("InitializeStockListError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/kline-daily/init-jobs",
    summary="初始化歷史 K 線資料",
    description="取得所有股票的歷史 K 線資料並寫入資料庫",
    response_description="初始化成功後返回載入的記錄數",
    responses=combine_responses(
        success_response(
            {"success": True, "records_loaded": 1000},
            "初始化成功"
        ),
        error_response(500, "KlineSyncError", "Kline synchronization failed", "K 線同步失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def initialize_historical_klines(
    request: Request,
    input_dto: InitializeHistoricalKlinesInputDTO,
    use_case: InitializeHistoricalKlinesUseCase = Depends(get_initialize_historical_klines_use_case)
):
    """
    初始化歷史 K 線資料
    
    取得所有股票的歷史 K 線資料（過去 2 年），從 Tiingo API 抓取並批次寫入資料庫。
    此操作會為每個股票載入歷史價格資料。
    """
    try:
        logger.api_info("POST", "/market-data/kline-daily/init-jobs")
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("InitializeHistoricalKlinesError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/fundamentals/init-jobs",
    summary="初始化歷史基本面資料",
    description="取得所有股票的歷史基本面資料並寫入資料庫",
    response_description="初始化成功後返回載入的記錄數",
    responses=combine_responses(
        success_response(
            {"success": True, "records_loaded": 500},
            "初始化成功"
        ),
        error_response(500, "FundamentalSyncError", "Fundamental synchronization failed", "基本面同步失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def initialize_historical_fundamentals(
    request: Request,
    input_dto: InitializeHistoricalFundamentalsInputDTO,
    use_case: InitializeHistoricalFundamentalsUseCase = Depends(get_initialize_historical_fundamentals_use_case)
):
    """
    初始化歷史基本面資料
    
    取得所有股票的歷史基本面資料（過去 2 年），從 Tiingo API 抓取並批次寫入資料庫。
    此操作會為每個股票載入歷史財務資料（EPS、ROE、Revenue）。
    """
    try:
        logger.api_info("POST", "/market-data/fundamentals/init-jobs")
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("InitializeHistoricalFundamentalsError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/kline-daily/sync-jobs",
    summary="同步每日 K 線資料",
    description="同步所有股票的最新 K 線資料（從上次更新日期到今日）",
    response_description="同步成功後返回更新的記錄數",
    responses=combine_responses(
        success_response(
            {"success": True, "updated_records": 50},
            "同步成功"
        ),
        error_response(500, "KlineSyncError", "Kline synchronization failed", "K 線同步失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def sync_daily_klines(
    request: Request,
    input_dto: SyncDailyKlinesInputDTO,
    use_case: SyncDailyKlinesUseCase = Depends(get_sync_daily_klines_use_case)
):
    """
    同步每日 K 線資料
    
    對每個股票查詢資料庫中的最新日期，從 Tiingo API 抓取（最新日期 + 1）到今日的 K 線資料，
    並以 append 模式寫入資料庫。此操作用於每日更新最新的價格資料。
    """
    try:
        logger.api_info("POST", "/market-data/kline-daily/sync-jobs")
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("SyncDailyKlinesError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/fundamentals/sync-jobs",
    summary="同步每日基本面資料",
    description="同步所有股票的最新基本面資料",
    response_description="同步成功後返回更新的記錄數",
    responses=combine_responses(
        success_response(
            {"success": True, "updated_records": 30},
            "同步成功"
        ),
        error_response(500, "FundamentalSyncError", "Fundamental synchronization failed", "基本面同步失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def sync_daily_fundamentals(
    request: Request,
    input_dto: SyncDailyFundamentalsInputDTO,
    use_case: SyncDailyFundamentalsUseCase = Depends(get_sync_daily_fundamentals_use_case)
):
    """
    同步每日基本面資料
    
    從 Tiingo API 取得所有股票的最新基本面資料，並寫入資料庫。
    此操作用於每日更新最新的財務資料。
    """
    try:
        logger.api_info("POST", "/market-data/fundamentals/sync-jobs")
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("SyncDailyFundamentalsError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/stocks/deltas",
    summary="檢測新市場股票",
    description="比較市場上的股票清單與本地資料庫，找出新增的股票",
    response_description="返回新增股票代碼列表",
    responses=combine_responses(
        success_response(
            {"new_symbols": ["AAPL", "GOOGL", "MSFT"]},
            "檢測成功"
        ),
        error_response(500, "StockInitializationError", "Stock detection failed", "股票檢測失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def detect_new_market_stocks(
    request: Request,
    use_case: DetectNewMarketStocksUseCase = Depends(get_detect_new_market_stocks_use_case)
):
    """
    檢測新市場股票
    
    從本地資料庫取得既有股票代碼，從 Tiingo API 取得最新股票清單，
    比較兩者的差集，返回市場上有但本地沒有的新增股票代碼列表。
    """
    try:
        logger.api_info("GET", "/market-data/stocks/deltas")
        
        # 建立輸入 DTO（GET 請求無需輸入參數）
        input_dto = DetectNewMarketStocksInputDTO()
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("DetectNewMarketStocksError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/stocks/backfill-jobs",
    summary="回填新股票歷史資料",
    description="為新增的股票回填歷史 K 線和基本面資料",
    response_description="回填成功後返回載入的記錄數",
    responses=combine_responses(
        success_response(
            {"success": True, "kline_records": 500, "fundamental_records": 100},
            "回填成功"
        ),
        error_response(500, "KlineSyncError", "Kline synchronization failed", "K 線同步失敗"),
        error_response(500, "FundamentalSyncError", "Fundamental synchronization failed", "基本面同步失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗")
    )
)
async def backfill_new_stock_historical_data(
    request: Request,
    input_dto: BackfillNewStockHistoricalDataInputDTO,
    use_case: BackfillNewStockHistoricalDataUseCase = Depends(get_backfill_new_stock_historical_data_use_case)
):
    """
    回填新股票歷史資料
    
    接收新增股票代碼列表，從 Tiingo API 抓取這些股票的歷史 K 線資料和基本面資料（過去 2 年），
    並批次寫入資料庫。此操作用於為新發現的股票補齊歷史資料。
    
    - **symbols**: 股票代碼列表（必填，至少包含一個股票代碼）
    """
    try:
        logger.api_info("POST", "/market-data/stocks/backfill-jobs", symbols=input_dto.symbols)
        
        # 將同步操作放到線程池執行，避免阻塞事件循環
        # 注意：asyncio.to_thread() 使用事件循環管理的線程池，會在事件循環關閉時自動清理
        result = await asyncio.to_thread(use_case.execute, input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("BackfillNewStockHistoricalDataError", str(e))
        return api_response_with_logging(e, request)




