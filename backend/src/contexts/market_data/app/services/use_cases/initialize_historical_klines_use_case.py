"""
initialize_historical_klines_use_case.py - 初始化歷史 K 線 Use Case
實作初始化歷史 K 線的業務邏輯
"""

import time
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
    1. 取得所有 active 股票列表
    2. 一次性查詢所有已有 K 線資料的 symbol（優化：避免重複處理）
    3. 過濾出沒有 K 線資料的股票
    4. 對每個需要處理的股票，抓取 Tiingo 歷史 K 線並寫入 KlineRepository
    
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
            # 1. 取得所有 active 股票（包含 listed_date）
            stocks = self.stock_repository.find_all(is_active=True)
            
            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 找到 {len(stocks)} 個股票")
            
            # 2. 一次性查詢所有已有 K 線資料的 symbol
            try:
                symbols_with_data = set(self.kline_repository.find_all_symbols_with_data())
                logger.info(f"InitializeHistoricalKlinesUseCase.execute - 已有 {len(symbols_with_data)} 個股票有 K 線資料")
            except Exception as e:
                logger.warn(f"InitializeHistoricalKlinesUseCase.execute - 查詢已有 K 線資料時發生錯誤: {str(e)}，將繼續處理所有股票")
                symbols_with_data = set()
            
            # 3. 過濾出沒有 K 線資料的股票
            stocks_to_process = [
                stock for stock in stocks 
                if stock.symbol.upper() not in symbols_with_data
            ]
            
            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 需要處理 {len(stocks_to_process)} 個股票（跳過 {len(stocks) - len(stocks_to_process)} 個已有資料的股票）")
            
            # 4. 對每個需要處理的股票，從 listed_date 開始抓到今天
            total_records = 0
            end_date = date.today()
            deactivated_count = 0
            
            for stock in stocks_to_process:
                symbol = stock.symbol
                start_date = stock.listed_date
                
                # 如果 listed_date 是未來日期，跳過
                if start_date > end_date:
                    logger.warn(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 的 listed_date ({start_date}) 是未來日期，跳過")
                    continue
                
                logger.info(f"InitializeHistoricalKlinesUseCase.execute - 開始處理股票 {symbol}，從 {start_date} 到 {end_date}")
                
                # 嘗試抓取，最多重試 2 次
                success = False
                klines = None
                
                for attempt in range(2):
                    try:
                        # 抓取 Tiingo 歷史 K 線
                        klines = self.market_data_source.get_kline_data(
                            symbol=symbol,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        if klines and len(klines) > 0:
                            # 批次寫入 KlineRepository（跳過存在性檢查，因為 init 場景已確認資料不存在）
                            self.kline_repository.save_batch(klines, skip_existence_check=True)
                            total_records += len(klines)
                            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 已載入股票 {symbol} 的 {len(klines)} 筆 K 線資料 (嘗試 {attempt + 1}/2)")
                            success = True
                            break
                        else:
                            logger.warn(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 無 K 線資料 (嘗試 {attempt + 1}/2)")
                            
                    except MarketSynchronizationError as e:
                        logger.warn(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 同步失敗 (嘗試 {attempt + 1}/2): {str(e)}")
                        if attempt == 1:
                            # 第 2 次也失敗
                            logger.error(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 2 次嘗試都失敗，將設為 inactive")
                    except Exception as e:
                        logger.error(f"InitializeHistoricalKlinesUseCase.execute - 處理股票 {symbol} 時發生錯誤 (嘗試 {attempt + 1}/2): {str(e)}")
                        if attempt == 1:
                            # 第 2 次也失敗
                            logger.error(f"InitializeHistoricalKlinesUseCase.execute - 股票 {symbol} 2 次嘗試都失敗，將設為 inactive")
                
                # 如果 2 次都失敗，將股票設為 inactive
                if not success:
                    try:
                        stock.deactivate()
                        self.stock_repository.save(stock)
                        deactivated_count += 1
                        logger.info(f"InitializeHistoricalKlinesUseCase.execute - 已將股票 {symbol} 設為 inactive")
                    except Exception as e:
                        logger.error(f"InitializeHistoricalKlinesUseCase.execute - 無法將股票 {symbol} 設為 inactive: {str(e)}")
                
                # 每個股票處理完後等待 0.5 秒，避免對 API 造成過大負擔
                time.sleep(0.5)
            
            logger.info(f"InitializeHistoricalKlinesUseCase.execute - 成功載入 {total_records} 筆 K 線記錄，已停用 {deactivated_count} 個股票")
            
            return InitializeHistoricalKlinesOutputDTO(
                success=True,
                records_loaded=total_records
            )
            
        except Exception as e:
            logger.error(f"InitializeHistoricalKlinesUseCase.execute - 未預期的錯誤: {str(e)}")
            raise KlineSyncError(f"初始化歷史 K 線失敗: {str(e)}")




