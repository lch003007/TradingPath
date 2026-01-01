"""
sync_daily_klines_use_case.py - 同步每日 K 線 Use Case
實作同步每日 K 線的業務邏輯
"""

import time
from datetime import date, datetime, timedelta
from typing import List, Optional
from src.contexts.market_data.app.dtos.sync_daily_klines_dto import (
    SyncDailyKlinesInputDTO,
    SyncDailyKlinesOutputDTO
)
from src.contexts.market_data.app.errors import KlineSyncError
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.contexts.market_data.domain.repositories.stock_update_history_repository import StockUpdateHistoryRepository
from src.contexts.market_data.domain.repositories.market_data_source import MarketDataSource
from src.contexts.market_data.domain.entities.kline_daily import KlineDaily
from src.contexts.market_data.domain.errors import MarketSynchronizationError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class SyncDailyKlinesUseCase:
    """
    同步每日 K 線 Use Case
    
    流程：
    1. 從 StockRepository 取得全部 active 股票 symbol
    2. 過濾掉今天已經更新過的股票（根據 stock_update_history）
    3. 對於每個需要更新的股票：
       - 從 Tiingo 抓取 7 天前 ～ 明天 的 K 線資料（一次性獲取所有指標：open, high, low, close, volume）
       - 查詢該股票在資料庫中的最新日期
       - 只保留比最新日期更新的資料
       - 逐筆寫入 KlineRepository
       - 更新 stock_update_history 的 updated_at 為當前時間
    4. 累計更新紀錄數
    5. 回傳同步結果
    
    錯誤：
    - KlineSyncError: K 線同步失敗
    """
    
    def __init__(
        self,
        stock_repository: StockRepository,
        kline_repository: KlineRepository,
        stock_update_history_repository: StockUpdateHistoryRepository,
        market_data_source: MarketDataSource
    ):
        """
        初始化 SyncDailyKlinesUseCase
        
        Args:
            stock_repository: 股票儲存庫
            kline_repository: K 線儲存庫
            stock_update_history_repository: 股票更新歷史儲存庫
            market_data_source: 市場資料來源
        """
        self.stock_repository = stock_repository
        self.kline_repository = kline_repository
        self.stock_update_history_repository = stock_update_history_repository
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
            # 1. 從 StockRepository 取得全部 active 股票 symbol
            stocks = self.stock_repository.find_all(is_active=True)
            all_symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"SyncDailyKlinesUseCase.execute - 找到 {len(all_symbols)} 個 active 股票")
            
            if not all_symbols:
                logger.info("SyncDailyKlinesUseCase.execute - 沒有 active 股票需要同步")
                return SyncDailyKlinesOutputDTO(
                    success=True,
                    updated_records=0
                )
            
            # 2. 批次查詢所有股票的更新歷史，然後根據時間規則過濾
            logger.info("SyncDailyKlinesUseCase.execute - 開始批次查詢所有股票的更新歷史")
            update_histories = self.stock_update_history_repository.find_by_symbols(all_symbols)
            
            # 獲取當前時間
            now = datetime.now()
            current_hour = now.hour
            today_12pm = now.replace(hour=12, minute=0, second=0, microsecond=0)
            one_day_ago = now - timedelta(days=1)
            
            symbols_to_update: List[str] = []
            skipped_count = 0
            
            for symbol in all_symbols:
                history = update_histories.get(symbol.upper())
                
                if history is None:
                    # 沒有記錄，需要更新
                    symbols_to_update.append(symbol)
                    continue
                
                updated_at = history.updated_at
                
                if current_hour >= 12:
                    # 當前時間是 12 點後
                    # 如果 updated_at 在今天 12 點後，則跳過
                    if updated_at >= today_12pm:
                        skipped_count += 1
                        logger.debug(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 在今天 12 點後已更新（{updated_at}），跳過")
                        continue
                    # 否則都抓取（包括 12 點前更新的、前幾天更新的）
                    symbols_to_update.append(symbol)
                else:
                    # 當前時間是 12 點前
                    # 如果 updated_at 在 24 小時內，則跳過
                    if updated_at >= one_day_ago:
                        skipped_count += 1
                        logger.debug(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 在 24 小時內已更新（{updated_at}），跳過")
                        continue
                    # 否則都抓取（即只有在更新超過一天的才會運作）
                    symbols_to_update.append(symbol)
            
            logger.info(f"SyncDailyKlinesUseCase.execute - 需要更新的股票數量: {len(symbols_to_update)} / {len(all_symbols)} (跳過 {skipped_count} 個)")
            
            if not symbols_to_update:
                logger.info("SyncDailyKlinesUseCase.execute - 所有股票今天都已更新，無需同步")
                return SyncDailyKlinesOutputDTO(
                    success=True,
                    updated_records=0
                )
            
            # 3. 對於每個需要更新的股票進行處理
            total_updated = 0
            today = date.today()
            tomorrow = today + timedelta(days=1)
            start_date = today - timedelta(days=7)  # 7 天前
            
            for symbol_idx, symbol in enumerate(symbols_to_update, 1):
                try:
                    logger.info(f"SyncDailyKlinesUseCase.execute - 處理第 {symbol_idx}/{len(symbols_to_update)} 個股票: {symbol}")
                    
                    # 從 Tiingo 抓取 K 線資料（一次性獲取所有指標）
                    try:
                        klines = self.market_data_source.get_kline_data(
                            symbol=symbol,
                            start_date=start_date,
                            end_date=tomorrow
                        )
                    except MarketSynchronizationError as e:
                        logger.error(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 從 Tiingo 抓取失敗: {str(e)}")
                        # 即使抓取失敗，也更新 stock_update_history，避免重複處理
                        try:
                            self.stock_update_history_repository.update_or_create(symbol)
                        except:
                            pass
                        # 處理完後 sleep 0.1 秒
                        time.sleep(0.1)
                        continue
                    
                    if not klines:
                        logger.info(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 沒有資料")
                        # 即使沒有資料，也更新 stock_update_history，避免重複查詢
                        self.stock_update_history_repository.update_or_create(symbol)
                        # 處理完後 sleep 0.1 秒
                        time.sleep(0.1)
                        continue
                    
                    # 查詢該股票在資料庫中的最新日期
                    latest_kline = self.kline_repository.find_latest_by_symbol(symbol, limit=1)
                    latest_date: Optional[date] = None
                    if latest_kline:
                        latest_date = latest_kline[0].date
                    
                    # 只保留比最新日期更新的資料
                    updated_klines: List[KlineDaily] = []
                    if latest_date is None:
                        # 如果沒有歷史資料，全部保留
                        updated_klines = klines
                    else:
                        # 只保留日期比最新日期更新的資料
                        updated_klines = [k for k in klines if k.date > latest_date]
                    
                    # 逐筆寫入 KlineRepository
                    if updated_klines:
                        for kline in updated_klines:
                            try:
                                self.kline_repository.save(kline)
                                total_updated += 1
                            except Exception as e:
                                logger.error(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 日期 {kline.date} 寫入失敗: {str(e)}")
                                continue
                        
                        logger.info(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 更新了 {len(updated_klines)} 筆 K 線資料")
                    else:
                        logger.info(f"SyncDailyKlinesUseCase.execute - 股票 {symbol} 沒有需要更新的資料")
                    
                    # 更新 stock_update_history 的 updated_at 為當前時間
                    self.stock_update_history_repository.update_or_create(symbol)
                    
                except Exception as e:
                    logger.error(f"SyncDailyKlinesUseCase.execute - 處理股票 {symbol} 時發生錯誤: {str(e)}")
                    # 即使發生錯誤，也更新 stock_update_history，避免重複處理
                    try:
                        self.stock_update_history_repository.update_or_create(symbol)
                    except:
                        pass
                
                # 每次處理完一個股票後，統一 sleep 0.1 秒（無論是否有資料或是否成功）
                time.sleep(0.1)
            
            logger.info(f"SyncDailyKlinesUseCase.execute - 成功更新 {total_updated} 筆 K 線記錄")
            
            return SyncDailyKlinesOutputDTO(
                success=True,
                updated_records=total_updated
            )
            
        except Exception as e:
            logger.error(f"SyncDailyKlinesUseCase.execute - 未預期的錯誤: {str(e)}")
            raise KlineSyncError(f"同步每日 K 線失敗: {str(e)}")
