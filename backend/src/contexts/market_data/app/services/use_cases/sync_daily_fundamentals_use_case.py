"""
sync_daily_fundamentals_use_case.py - 同步每日基本面 Use Case
實作同步每日基本面的業務邏輯
"""

from src.contexts.market_data.app.dtos.sync_daily_fundamentals_dto import (
    SyncDailyFundamentalsInputDTO,
    SyncDailyFundamentalsOutputDTO
)
from src.contexts.market_data.app.errors import FundamentalSyncError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.fundamental_repository import FundamentalRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SyncDailyFundamentalsUseCase:
    """
    同步每日基本面 Use Case
    
    流程：
    1. 取得最新基本面資料（直接由 Tiingo 提供）
    2. 寫入 FundamentalRepository
    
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
        初始化 SyncDailyFundamentalsUseCase
        
        Args:
            stock_repository: 股票儲存庫
            fundamental_repository: 基本面儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.fundamental_repository = fundamental_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: SyncDailyFundamentalsInputDTO) -> SyncDailyFundamentalsOutputDTO:
        """
        執行同步每日基本面流程
        
        Args:
            input_dto: 同步每日基本面輸入 DTO
            
        Returns:
            SyncDailyFundamentalsOutputDTO: 同步每日基本面輸出 DTO
            
        Raises:
            FundamentalSyncError: 基本面同步失敗
        """
        logger.info("SyncDailyFundamentalsUseCase.execute - 開始同步每日基本面")
        
        try:
            # 1. 取得全部股票 symbol
            stocks = self.stock_repository.find_all(is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"SyncDailyFundamentalsUseCase.execute - 找到 {len(symbols)} 個股票")
            
            # 2. 對每個股票，取得最新基本面資料並寫入 Repository
            total_updated = 0
            
            for symbol in symbols:
                try:
                    # 取得最新基本面資料（直接由 Tiingo 提供）
                    latest_fundamental = self.market_data_source.get_latest_fundamental(symbol)
                    
                    if latest_fundamental:
                        # 檢查是否已存在
                        existing = self.fundamental_repository.exists_by_symbol_and_date(
                            symbol=symbol,
                            date=latest_fundamental.date
                        )
                        
                        if not existing:
                            # 寫入 FundamentalRepository
                            self.fundamental_repository.save(latest_fundamental)
                            total_updated += 1
                            logger.info(f"SyncDailyFundamentalsUseCase.execute - 已更新股票 {symbol} 的基本面資料")
                        else:
                            logger.info(f"SyncDailyFundamentalsUseCase.execute - 股票 {symbol} 的基本面資料已存在，跳過")
                    else:
                        logger.warn(f"SyncDailyFundamentalsUseCase.execute - 股票 {symbol} 無最新基本面資料")
                        
                except MarketSynchronizationError as e:
                    logger.error(f"SyncDailyFundamentalsUseCase.execute - 股票 {symbol} 同步失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
                except Exception as e:
                    logger.error(f"SyncDailyFundamentalsUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"SyncDailyFundamentalsUseCase.execute - 成功更新 {total_updated} 筆基本面記錄")
            
            return SyncDailyFundamentalsOutputDTO(
                success=True,
                updated_records=total_updated
            )
            
        except Exception as e:
            logger.error(f"SyncDailyFundamentalsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise FundamentalSyncError(f"同步每日基本面失敗: {str(e)}")




