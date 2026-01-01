"""
daily_market_data_sync_job.py - 每日市場資料同步 Job
實作每日定時同步股票清單和 K 線資料的任務
"""

import threading
from datetime import datetime, timedelta
from typing import Optional

from src.contexts.market_data.app.dtos.initialize_stock_list_dto import InitializeStockListInputDTO
from src.contexts.market_data.app.dtos.sync_daily_klines_dto import SyncDailyKlinesInputDTO
from src.contexts.market_data.app.services.use_cases.initialize_stock_list_use_case import InitializeStockListUseCase
from src.contexts.market_data.app.services.use_cases.sync_daily_klines_use_case import SyncDailyKlinesUseCase
from src.core.logger.logger import logger


class DailyMarketDataSyncJob:
    """
    每日市場資料同步 Job
    
    功能：
    1. 每天中午 12:00 後將 updateFlag 設為 TRUE
    2. 每分鐘檢查 updateFlag，如果為 TRUE 則執行：
       - 初始化股票清單
       - 同步每日 K 線資料
    3. 程式啟動時預設 updateFlag 為 TRUE，立即執行一次
    """
    
    def __init__(
        self,
        initialize_stock_list_use_case: InitializeStockListUseCase,
        sync_daily_klines_use_case: SyncDailyKlinesUseCase
    ):
        """
        初始化 DailyMarketDataSyncJob
        
        Args:
            initialize_stock_list_use_case: 初始化股票清單 Use Case
            sync_daily_klines_use_case: 同步每日 K 線 Use Case
        """
        self.initialize_stock_list_use_case = initialize_stock_list_use_case
        self.sync_daily_klines_use_case = sync_daily_klines_use_case
        
        # 預設為 TRUE，程式啟動時立即執行一次
        self.update_flag = True
        self._lock = threading.Lock()
        self._running = False
        self._timer: Optional[threading.Timer] = None
        self._daily_timer: Optional[threading.Timer] = None
    
    def start(self):
        """啟動 Job"""
        if self._running:
            logger.warn("DailyMarketDataSyncJob - Job 已經在運行中")
            return
        
        self._running = True
        logger.info("DailyMarketDataSyncJob - 啟動每日市場資料同步 Job")
        
        # 程式啟動時預設 flag 為 TRUE，立即執行一次
        # 執行後將 flag 設為 FALSE，避免後續立即重複執行
        with self._lock:
            if self.update_flag:
                self.update_flag = False
                # 在鎖外執行同步，避免長時間佔用鎖
                should_execute = True
            else:
                should_execute = False
        
        if should_execute:
            self._execute_sync()
        
        # 啟動每分鐘檢查的定時器（60秒後開始第一次檢查）
        self._schedule_minute_check()
        
        # 啟動每天 12:00 設定 flag 的定時器
        self._schedule_daily_flag_reset()
    
    def stop(self):
        """停止 Job"""
        self._running = False
        if self._timer:
            self._timer.cancel()
        if self._daily_timer:
            self._daily_timer.cancel()
        logger.info("DailyMarketDataSyncJob - 停止每日市場資料同步 Job")
    
    def _schedule_minute_check(self):
        """安排每分鐘檢查的任務"""
        if not self._running:
            return
        
        # 執行檢查（60 秒後執行第一次檢查，之後每 60 秒檢查一次）
        self._timer = threading.Timer(60.0, self._check_and_execute_periodic)
        self._timer.start()
    
    def _check_and_execute_periodic(self):
        """定期檢查 flag 並執行同步（用於定時器調用）"""
        # 執行檢查
        self._check_and_execute()
        
        # 安排下一次檢查（60 秒後）
        if self._running:
            self._schedule_minute_check()
    
    def _schedule_daily_flag_reset(self):
        """安排每天 12:00 後設定 flag 的任務"""
        if not self._running:
            return
        
        now = datetime.now()
        # 計算下一次 12:00 的時間
        target_time = now.replace(hour=12, minute=0, second=0, microsecond=0)
        
        # 如果現在已經過了今天的 12:00，就設為明天的 12:00
        if now >= target_time:
            target_time += timedelta(days=1)
        
        # 計算需要等待的秒數
        wait_seconds = (target_time - now).total_seconds()
        
        logger.info(f"DailyMarketDataSyncJob - 下一次 flag 重置時間: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 設定定時器
        self._daily_timer = threading.Timer(wait_seconds, self._reset_flag_daily)
        self._daily_timer.start()
    
    def _reset_flag_daily(self):
        """每天 12:00 後重置 flag 為 TRUE"""
        with self._lock:
            self.update_flag = True
            logger.info("DailyMarketDataSyncJob - 每天 12:00 後，已將 updateFlag 設為 TRUE")
        
        # 安排下一次重置（明天 12:00）
        self._schedule_daily_flag_reset()
    
    def _check_and_execute(self):
        """檢查 flag 並執行同步"""
        with self._lock:
            if self.update_flag:
                # 將 flag 設為 FALSE，避免重複執行
                self.update_flag = False
                should_execute = True
            else:
                should_execute = False
        
        if should_execute:
            self._execute_sync()
    
    def _execute_sync(self):
        """
        執行同步任務
        
        注意：此方法在後台線程中執行，不會阻塞事件循環
        """
        logger.info("DailyMarketDataSyncJob - 開始執行每日市場資料同步")
        
        # 在後台線程中執行同步任務，避免阻塞事件循環
        def run_sync():
            try:
                # 1. 初始化股票清單
                logger.info("DailyMarketDataSyncJob - 執行步驟 1: 初始化股票清單")
                try:
                    init_result = self.initialize_stock_list_use_case.execute(InitializeStockListInputDTO())
                    logger.info(f"DailyMarketDataSyncJob - 初始化股票清單完成，總數: {init_result.total_stocks}")
                except Exception as e:
                    logger.error(f"DailyMarketDataSyncJob - 初始化股票清單失敗: {str(e)}")
                
                # 2. 同步每日 K 線資料
                logger.info("DailyMarketDataSyncJob - 執行步驟 2: 同步每日 K 線資料")
                try:
                    sync_result = self.sync_daily_klines_use_case.execute(SyncDailyKlinesInputDTO())
                    logger.info(f"DailyMarketDataSyncJob - 同步每日 K 線資料完成，更新記錄數: {sync_result.updated_records}")
                except Exception as e:
                    logger.error(f"DailyMarketDataSyncJob - 同步每日 K 線資料失敗: {str(e)}")
                
                logger.info("DailyMarketDataSyncJob - 每日市場資料同步完成")
                
            except Exception as e:
                logger.error(f"DailyMarketDataSyncJob - 執行同步任務時發生錯誤: {str(e)}")
        
        # 在後台線程中執行，不阻塞主線程
        sync_thread = threading.Thread(target=run_sync, daemon=True, name="DailyMarketDataSync")
        sync_thread.start()

