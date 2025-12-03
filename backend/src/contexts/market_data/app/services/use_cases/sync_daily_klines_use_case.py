"""
sync_daily_klines_use_case.py - 同步每日 K 線 Use Case
實作同步每日 K 線的業務邏輯
"""

from datetime import date, timedelta
from src.contexts.market_data.app.dtos.sync_daily_klines_dto import (
    SyncDailyKlinesInputDTO,
    SyncDailyKlinesOutputDTO
)
from src.contexts.market_data.app.errors import KlineSyncError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SyncDailyKlinesUseCase:
    """
    同步每日 K 線 Use Case
    
    流程：
    1. 從 StockRepository 取得全部股票 symbol
    2. 對每個 symbol：查詢 KlineRepository 最新日期
    3. 從 Tiingo 抓 (最新日期 + 1) 到今日 的 K 線
    4. 寫入 KlineRepository（append 模式）
    5. 累計更新紀錄數
    6. 回傳同步結果
    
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
        初始化 SyncDailyKlinesUseCase
        
        Args:
            stock_repository: 股票儲存庫
            kline_repository: K 線儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.kline_repository = kline_repository
        self.market_data_source = market_data_source
    
    @handle_app_errors
    def execute(self, input_dto: SyncDailyKlinesInputDTO) -> SyncDailyKlinesOutputDTO:
        """
        執行同步每日 K 線流程
        
        Args:
            input_dto: 同步每日 K 線輸入 DTO
            
        Returns:
            SyncDailyKlinesOutputDTO: 同步每日 K 線輸出 DTO
            
        Raises:
            KlineSyncError: K 線同步失敗
        """
        logger.info("SyncDailyKlinesUseCase.execute - 開始同步每日 K 線")
        
        try:
            # 1. 從 StockRepository 取得全部股票 symbol
            stocks = self.stock_repository.find_all(is_active=True)
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"SyncDailyKlinesUseCase.execute - 找到 {len(symbols)} 個股票")
            
            # 2. 對每個 symbol 進行同步
            total_updated = 0
            today = date.today()
            
            for symbol in symbols:
                try:
                    # 查詢 KlineRepository 最新日期
                    latest_klines = self.kline_repository.find_latest_by_symbol(symbol, limit=1)
                    
                    if latest_klines and len(latest_klines) > 0:
                        latest_date = latest_klines[0].date
                        start_date = latest_date + timedelta(days=1)
                    else:
                        # 如果沒有歷史資料，從 30 天前開始
                        start_date = today - timedelta(days=30)
                    
                    # 如果最新日期已經是今天或未來，跳過
                    if start_date > today:
                        logger.info(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 已是最新資料，跳過")
                        continue
                    
                    # 3. 從 Tiingo 抓 (最新日期 + 1) 到今日 的 K 線
                    klines = self.market_data_source.get_kline_data(
                        symbol=symbol,
                        start_date=start_date,
                        end_date=today
                    )
                    
                    if klines:
                        # 4. 寫入 KlineRepository（append 模式）
                        self.kline_repository.save_batch(klines)
                        total_updated += len(klines)
                        logger.info(f"SyncDailyKlinesUseCase.execute - 已更新股票 {symbol} 的 {len(klines)} 筆 K 線資料")
                    else:
                        logger.info(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 無新 K 線資料")
                        
                except MarketSynchronizationError as e:
                    logger.error(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 同步失敗: {str(e)}")
                    # 繼續處理下一個股票
                    continue
                except Exception as e:
                    logger.error(f"SyncDailyKlinesUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 繼續處理下一個股票
                    continue
            
            logger.info(f"SyncDailyKlinesUseCase.execute - 成功更新 {total_updated} 筆 K 線記錄")
            
            return SyncDailyKlinesOutputDTO(
                success=True,
                updated_records=total_updated
            )
            
        except Exception as e:
            logger.error(f"SyncDailyKlinesUseCase.execute - 未預期的錯誤: {str(e)}")
            raise KlineSyncError(f"同步每日 K 線失敗: {str(e)}")




