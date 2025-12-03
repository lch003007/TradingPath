"""
initialize_historical_klines_use_case.py - 初始化歷史 K 線 Use Case
實作初始化歷史 K 線的業務邏輯
"""

from datetime import date, timedelta
from src.contexts.market_data.app.dtos.initialize_historical_klines_dto import (
    InitializeHistoricalKlinesInputDTO,
    InitializeHistoricalKlinesOutputDTO
)
from src.contexts.market_data.app.errors import KlineSyncError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class InitializeHistoricalKlinesUseCase:
    """
    初始化歷史 K 線 Use Case
    
    流程：
    1. 取得股票 symbol 列表
    2. 抓取 Tiingo 歷史 K 線
    3. 寫入 KlineRepository
    
    錯誤：
    - KlineSyncError: K 線同步失敗
    """
    
    def __init__(
        self,
        stock_repository: StockRepository,
        kline_repository: KlineRepository,
        market_data_source: MarketDataSource
    ):
        """
        初始化 InitializeHistoricalKlinesUseCase
        
        Args:
            stock_repository: 股票儲存庫
            kline_repository: K 線儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.kline_repository = kline_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: InitializeHistoricalKlinesInputDTO) -> InitializeHistoricalKlinesOutputDTO:
        """
        執行初始化歷史 K 線流程
        
        Args:
            input_dto: 初始化歷史 K 線輸入 DTO
            
        Returns:
            InitializeHistoricalKlinesOutputDTO: 初始化歷史 K 線輸出 DTO
            
        Raises:
            KlineSyncError: K 線同步失敗
        """
        logger.info("InitializeHistoricalKlinesUseCase.execute - 開始初始化歷史 K 線")
        
        try:
            # 1. 取得股票 symbol 列表
            stocks = self.stock_repository.find_all(is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 找到 {len(symbols)} 個股票")
            
            # 2. 對每個股票，抓取歷史 K 線並寫入 Repository
            total_records = 0
            end_date = date.today()
            start_date = end_date - timedelta(days=365 * 2)  # 抓取過去 2 年的資料
            
            for symbol in symbols:
                try:
                    # 抓取 Tiingo 歷史 K 線
                    klines = self.market_data_source.get_kline_data(
                        symbol=symbol,
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    if klines:
                        # 批次寫入 KlineRepository
                        self.kline_repository.save_batch(klines)
                        total_records += len(klines)
                        logger.info(f"InitializeHistoricalKlinesUseCase.execute - 已載入股票 {symbol} 的 {len(klines)} 筆 K 線資料")
                    else:
                        logger.warn(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 無 K 線資料")
                        
                except MarketSynchronizationError as e:
                    logger.error(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 同步失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
                except Exception as e:
                    logger.error(f"InitializeHistoricalKlinesUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 成功載入 {total_records} 筆 K 線記錄")
            
            return InitializeHistoricalKlinesOutputDTO(
                success=True,
                records_loaded=total_records
            )
            
        except Exception as e:
            logger.error(f"InitializeHistoricalKlinesUseCase.execute - 未預期的錯誤: {str(e)}")
            raise KlineSyncError(f"初始化歷史 K 線失敗: {str(e)}")




