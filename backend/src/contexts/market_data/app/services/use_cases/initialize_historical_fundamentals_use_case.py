"""
initialize_historical_fundamentals_use_case.py - 初始化歷史基本面 Use Case
實作初始化歷史基本面的業務邏輯
"""

from datetime import date, timedelta
from src.contexts.market_data.app.dtos.initialize_historical_fundamentals_dto import (
    InitializeHistoricalFundamentalsInputDTO,
    InitializeHistoricalFundamentalsOutputDTO
)
from src.contexts.market_data.app.errors import FundamentalSyncError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.fundamental_repository import FundamentalRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class InitializeHistoricalFundamentalsUseCase:
    """
    初始化歷史基本面 Use Case
    
    流程：
    1. 取得全部股票 symbol
    2. 抓取 Tiingo 歷史基本面
    3. 寫入 FundamentalRepository
    
    錯誤：
    - FundamentalSyncError: 基本面同步失敗
    """
    
    def __init__(
        self,
        stock_repository: StockRepository,
        fundamental_repository: FundamentalRepository,
        market_data_source: MarketDataSource
    ):
        """
        初始化 InitializeHistoricalFundamentalsUseCase
        
        Args:
            stock_repository: 股票儲存庫
            fundamental_repository: 基本面儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.fundamental_repository = fundamental_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: InitializeHistoricalFundamentalsInputDTO) -> InitializeHistoricalFundamentalsOutputDTO:
        """
        執行初始化歷史基本面流程
        
        Args:
            input_dto: 初始化歷史基本面輸入 DTO
            
        Returns:
            InitializeHistoricalFundamentalsOutputDTO: 初始化歷史基本面輸出 DTO
            
        Raises:
            FundamentalSyncError: 基本面同步失敗
        """
        logger.info("InitializeHistoricalFundamentalsUseCase.execute - 開始初始化歷史基本面")
        
        try:
            # 1. 取得全部股票 symbol
            stocks = self.stock_repository.find_all(is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"InitializeHistoricalFundamentalsUseCase.execute - 找到 {len(symbols)} 個股票")
            
            # 2. 對每個股票，抓取歷史基本面並寫入 Repository
            total_records = 0
            end_date = date.today()
            start_date = end_date - timedelta(days=365 * 2)  # 抓取過去 2 年的資料
            
            for symbol in symbols:
                try:
                    # 抓取 Tiingo 歷史基本面
                    fundamentals = self.market_data_source.get_fundamental_data(
                        symbol=symbol,
                        start_date=start_date,
                        end_date=end_date
                    )
                    
                    if fundamentals:
                        # 批次寫入 FundamentalRepository
                        self.fundamental_repository.save_batch(fundamentals)
                        total_records += len(fundamentals)
                        logger.info(f"InitializeHistoricalFundamentalsUseCase.execute - 已載入股票 {symbol} 的 {len(fundamentals)} 筆基本面資料")
                    else:
                        logger.warn(f"InitializeHistoricalFundamentalsUseCase.execute - 股票 {symbol} 無基本面資料")
                        
                except MarketSynchronizationError as e:
                    logger.error(f"InitializeHistoricalFundamentalsUseCase.execute - 股票 {symbol} 同步失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
                except Exception as e:
                    logger.error(f"InitializeHistoricalFundamentalsUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"InitializeHistoricalFundamentalsUseCase.execute - 成功載入 {total_records} 筆基本面記錄")
            
            return InitializeHistoricalFundamentalsOutputDTO(
                success=True,
                records_loaded=total_records
            )
            
        except Exception as e:
            logger.error(f"InitializeHistoricalFundamentalsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise FundamentalSyncError(f"初始化歷史基本面失敗: {str(e)}")




