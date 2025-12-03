"""
backfill_new_stock_historical_data_use_case.py - 回填新股票歷史資料 Use Case
實作回填新股票歷史資料的業務邏輯
"""

from datetime import date, timedelta
from src.contexts.market_data.app.dtos.backfill_new_stock_historical_data_dto import (
    BackfillNewStockHistoricalDataInputDTO,
    BackfillNewStockHistoricalDataOutputDTO
)
from src.contexts.market_data.app.errors import KlineSyncError, FundamentalSyncError
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.contexts.market_data.domain.repositories.fundamental_repository import FundamentalRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class BackfillNewStockHistoricalDataUseCase:
    """
    回填新股票歷史資料 Use Case
    
    流程：
    1. 接收新增股票 symbol 列表
    2. 抓取 Tiingo 歷史 K 線資料
    3. 抓取 Tiingo 歷史基本面資料
    4. 寫入 repositories
    
    錯誤：
    - KlineSyncError: K 線同步失敗
    - FundamentalSyncError: 基本面同步失敗
    """
    
    def __init__(
        self,
        kline_repository: KlineRepository,
        fundamental_repository: FundamentalRepository,
        market_data_source: MarketDataSource
    ):
        """
        初始化 BackfillNewStockHistoricalDataUseCase
        
        Args:
            kline_repository: K 線儲存庫
            fundamental_repository: 基本面儲存庫
            market_data_source: 市場資料來源
        """
        self.kline_repository = kline_repository
        self.fundamental_repository = fundamental_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: BackfillNewStockHistoricalDataInputDTO) -> BackfillNewStockHistoricalDataOutputDTO:
        """
        執行回填新股票歷史資料流程
        
        Args:
            input_dto: 回填新股票歷史資料輸入 DTO
            
        Returns:
            BackfillNewStockHistoricalDataOutputDTO: 回填新股票歷史資料輸出 DTO
            
        Raises:
            KlineSyncError: K 線同步失敗
            FundamentalSyncError: 基本面同步失敗
        """
        logger.info(f"BackfillNewStockHistoricalDataUseCase.execute - 開始回填 {len(input_dto.symbols)} 個新股票的歷史資料")
        
        try:
            total_kline_records = 0
            total_fundamental_records = 0
            end_date = date.today()
            start_date = end_date - timedelta(days=365 * 2)  # 抓取過去 2 年的資料
            
            # 對每個股票進行回填
            for symbol in input_dto.symbols:
                try:
                    symbol_upper = symbol.upper()
                    logger.info(f"BackfillNewStockHistoricalDataUseCase.execute - 處理股票 {symbol_upper}")
                    
                    # 2. 抓取 Tiingo 歷史 K 線資料
                    try:
                        klines = self.market_data_source.get_kline_data(
                            symbol=symbol_upper,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        if klines:
                            self.kline_repository.save_batch(klines)
                            total_kline_records += len(klines)
                            logger.info(f"BackfillNewStockHistoricalDataUseCase.execute - 已載入股票 {symbol_upper} 的 {len(klines)} 筆 K 線資料")
                        else:
                            logger.warn(f"BackfillNewStockHistoricalDataUseCase.execute - 股票 {symbol_upper} 無 K 線資料")
                    except MarketSynchronizationError as e:
                        logger.error(f"BackfillNewStockHistoricalDataUseCase.execute - 股票 {symbol_upper} K 線同步失敗: {str(e)}")
                        # 繼續處理基本面資料
                    
                    # 3. 抓取 Tiingo 歷史基本面資料
                    try:
                        fundamentals = self.market_data_source.get_fundamental_data(
                            symbol=symbol_upper,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        if fundamentals:
                            self.fundamental_repository.save_batch(fundamentals)
                            total_fundamental_records += len(fundamentals)
                            logger.info(f"BackfillNewStockHistoricalDataUseCase.execute - 已載入股票 {symbol_upper} 的 {len(fundamentals)} 筆基本面資料")
                        else:
                            logger.warn(f"BackfillNewStockHistoricalDataUseCase.execute - 股票 {symbol_upper} 無基本面資料")
                    except MarketSynchronizationError as e:
                        logger.error(f"BackfillNewStockHistoricalDataUseCase.execute - 股票 {symbol_upper} 基本面同步失敗: {str(e)}")
                        # 繼續處理下一個股票
                    
                except Exception as e:
                    logger.error(f"BackfillNewStockHistoricalDataUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"BackfillNewStockHistoricalDataUseCase.execute - 成功回填 {total_kline_records} 筆 K 線記錄和 {total_fundamental_records} 筆基本面記錄")
            
            return BackfillNewStockHistoricalDataOutputDTO(
                success=True,
                kline_records=total_kline_records,
                fundamental_records=total_fundamental_records
            )
            
        except Exception as e:
            logger.error(f"BackfillNewStockHistoricalDataUseCase.execute - 未預期的錯誤: {str(e)}")
            raise KlineSyncError(f"回填新股票歷史資料失敗: {str(e)}")




