"""
execute_strategy_monitoring_cycle_use_case.py - 執行策略監督週期 Use Case
實作執行策略監督週期的業務邏輯
"""

from typing import List
from src.contexts.alert.app.dtos.execute_strategy_monitoring_cycle_dto import (
    ExecuteStrategyMonitoringCycleInputDTO,
    ExecuteStrategyMonitoringCycleOutputDTO
)
from src.contexts.alert.app.errors import AlertNotFoundError, AlertOperationError
from src.contexts.alert.domain.repositories.strategy_monitor_task_repository import StrategyMonitorTaskRepository
from src.contexts.alert.domain.repositories.monitor_config_repository import MonitorConfigRepository
from src.contexts.alert.domain.entities.strategy_signal import StrategySignal
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors
from .evaluate_buy_signal_use_case import StrategyEvaluationService
from .write_alert_log_use_case import WriteAlertLogUseCase
from .batch_push_alert_notification_use_case import BatchPushAlertNotificationUseCase
from .push_alert_notification_use_case import PushAlertNotificationInputDTO


class MarketDataService:
    """
    市場資料服務介面
    
    用於取得股票當前價格
    實際實作應在 Infrastructure 層提供適配器，調用 MarketData Context
    """
    
    def get_current_price(self, symbol: str) -> float:
        """
        取得股票當前價格
        
        Args:
            symbol: 股票代碼
            
        Returns:
            股票當前價格
            
        Raises:
            Exception: 取得價格失敗
        """
        # TODO: 實際實作時需要調用 MarketData Context 的服務
        # 這裡先拋出異常，提示需要實作
        raise NotImplementedError(
            "MarketDataService.get_current_price 需要實作。"
            "請在 Infrastructure 層提供適配器，調用 MarketData Context 的服務。"
        )


class ExecuteStrategyMonitoringCycleUseCase:
    """
    執行策略監督週期 Use Case
    
    流程：
    1. 依 taskId 取得 StrategyMonitorTask
    2. 讀取 MonitorConfig
    3. 使用 snapshotStockPoolSymbols 或 symbols 作為監督清單
    4. 依清單逐一計算 BUY / SELL
    5. 大量訊號 → 使用 BatchPushAlertNotification
    6. 寫入 AlertLog
    7. 回傳 alerts_generated
    
    錯誤：
    - AlertNotFoundError: 任務或監督設定不存在
    - AlertOperationError: 執行策略監督週期操作失敗
    """
    
    def __init__(
        self,
        strategy_monitor_task_repository: StrategyMonitorTaskRepository,
        monitor_config_repository: MonitorConfigRepository,
        strategy_evaluation_service: StrategyEvaluationService,
        write_alert_log_use_case: WriteAlertLogUseCase,
        batch_push_alert_notification_use_case: BatchPushAlertNotificationUseCase,
        market_data_service: MarketDataService
    ):
        """
        初始化 ExecuteStrategyMonitoringCycleUseCase
        
        Args:
            strategy_monitor_task_repository: 策略監督任務儲存庫
            monitor_config_repository: 監督設定儲存庫
            strategy_evaluation_service: 策略評估服務
            write_alert_log_use_case: 寫入警報日誌用例
            batch_push_alert_notification_use_case: 批次推送警報通知用例
            market_data_service: 市場資料服務
        """
        self.strategy_monitor_task_repository = strategy_monitor_task_repository
        self.monitor_config_repository = monitor_config_repository
        self.strategy_evaluation_service = strategy_evaluation_service
        self.write_alert_log_use_case = write_alert_log_use_case
        self.batch_push_alert_notification_use_case = batch_push_alert_notification_use_case
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: ExecuteStrategyMonitoringCycleInputDTO) -> ExecuteStrategyMonitoringCycleOutputDTO:
        """
        執行執行策略監督週期流程
        
        Args:
            input_dto: 執行策略監督週期輸入 DTO
            
        Returns:
            ExecuteStrategyMonitoringCycleOutputDTO: 執行策略監督週期輸出 DTO
            
        Raises:
            AlertNotFoundError: 任務或監督設定不存在
            AlertOperationError: 執行策略監督週期操作失敗
        """
        logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 開始執行策略監督週期 task_id={input_dto.task_id}")
        
        try:
            # 驗證輸入資料（DTO的Pydantic驗證已經處理了ID必須是正整數）
            if input_dto.task_id is None or input_dto.task_id <= 0:
                raise AlertNotFoundError("任務 ID 不可為空且必須是正整數")
            
            # 依 taskId 取得 StrategyMonitorTask
            task = self.strategy_monitor_task_repository.find_by_id(input_dto.task_id)
            
            if task is None:
                logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 找不到策略監督任務 task_id={input_dto.task_id}")
                raise AlertNotFoundError(f"找不到策略監督任務: {input_dto.task_id}")
            
            # 讀取 MonitorConfig
            monitor_config = self.monitor_config_repository.find_by_id(task.monitor_config_id)
            
            if monitor_config is None:
                logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 找不到監督設定 monitor_config_id={task.monitor_config_id}")
                raise AlertNotFoundError(f"找不到監督設定: {task.monitor_config_id}")
            
            logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 已取得監督設定 monitor_config_id={monitor_config.monitor_config_id}")
            
            # 使用 snapshotStockPoolSymbols 或 symbols 作為監督清單
            symbols_to_monitor = monitor_config.get_all_symbols()
            
            if not symbols_to_monitor:
                logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 監督清單為空 monitor_config_id={monitor_config.monitor_config_id}")
                # 如果清單為空，直接返回成功，但 alerts_generated 為 0
                return ExecuteStrategyMonitoringCycleOutputDTO(
                    success=True,
                    alerts_generated=0
                )
            
            logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 開始監督 {len(symbols_to_monitor)} 支股票")
            
            # 依清單逐一計算 BUY / SELL
            generated_signals: List[StrategySignal] = []
            notification_dtos: List[PushAlertNotificationInputDTO] = []
            
            for symbol in symbols_to_monitor:
                try:
                    # 取得股票當前價格
                    try:
                        current_price = self.market_data_service.get_current_price(symbol)
                    except Exception as e:
                        logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 取得股票價格失敗 symbol={symbol} error={str(e)}")
                        # 跳過這支股票，繼續處理其他股票
                        continue
                    
                    # 評估買入訊號
                    buy_signal = None
                    try:
                        buy_signal = self.strategy_evaluation_service.evaluate_buy_signal(
                            strategy_id=monitor_config.strategy_id,
                            symbol=symbol
                        )
                    except Exception as e:
                        logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 評估買入訊號失敗 symbol={symbol} error={str(e)}")
                        # 繼續處理，不中斷整個流程
                    
                    # 評估賣出訊號
                    sell_signal = None
                    try:
                        sell_signal = self.strategy_evaluation_service.evaluate_sell_signal(
                            strategy_id=monitor_config.strategy_id,
                            symbol=symbol
                        )
                    except Exception as e:
                        logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 評估賣出訊號失敗 symbol={symbol} error={str(e)}")
                        # 繼續處理，不中斷整個流程
                    
                    # 處理產生的訊號
                    for signal in [buy_signal, sell_signal]:
                        if signal is not None:
                            generated_signals.append(signal)
                            
                            # 建立通知訊息 DTO
                            notification_dto = PushAlertNotificationInputDTO(
                                monitor_config_id=monitor_config.monitor_config_id,
                                strategy_id=monitor_config.strategy_id,
                                symbol=symbol,
                                signal_type=str(signal.signal_type),
                                message=f"策略 {monitor_config.strategy_id} 對 {symbol} 產生 {str(signal.signal_type)} 訊號",
                                price=current_price
                            )
                            notification_dtos.append(notification_dto)
                            
                            # 寫入 AlertLog
                            try:
                                from src.contexts.alert.app.dtos.write_alert_log_dto import WriteAlertLogInputDTO
                                from datetime import datetime
                                
                                alert_log_dto = WriteAlertLogInputDTO(
                                    monitor_config_id=monitor_config.monitor_config_id,
                                    strategy_id=monitor_config.strategy_id,
                                    symbol=symbol,
                                    signal_type=str(signal.signal_type),
                                    timestamp=signal.timestamp,
                                    price=current_price
                                )
                                
                                self.write_alert_log_use_case.execute(alert_log_dto)
                                logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 已寫入警報日誌 symbol={symbol} signal_type={str(signal.signal_type)}")
                            except Exception as e:
                                logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 寫入警報日誌失敗 symbol={symbol} error={str(e)}")
                                # 繼續處理，不中斷整個流程
                
                except Exception as e:
                    logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 處理股票失敗 symbol={symbol} error={str(e)}")
                    # 繼續處理其他股票，不中斷整個流程
                    continue
            
            # 大量訊號 → 使用 BatchPushAlertNotification
            if notification_dtos:
                try:
                    from src.contexts.alert.app.dtos.batch_push_alert_notification_dto import BatchPushAlertNotificationInputDTO
                    
                    batch_notification_dto = BatchPushAlertNotificationInputDTO(
                        notifications=notification_dtos
                    )
                    
                    self.batch_push_alert_notification_use_case.execute(batch_notification_dto)
                    logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 成功批次推送 {len(notification_dtos)} 筆通知")
                except Exception as e:
                    logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 批次推送通知失敗: {str(e)}")
                    # 不中斷整個流程，繼續標記任務已執行
            
            # 標記任務已執行
            try:
                task.mark_executed()
                self.strategy_monitor_task_repository.save(task)
                logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 已標記任務已執行 task_id={task.task_id}")
            except Exception as e:
                logger.warn(f"ExecuteStrategyMonitoringCycleUseCase.execute - 標記任務已執行失敗: {str(e)}")
                # 不中斷整個流程
            
            alerts_generated = len(generated_signals)
            logger.info(f"ExecuteStrategyMonitoringCycleUseCase.execute - 完成策略監督週期 task_id={input_dto.task_id} alerts_generated={alerts_generated}")
            
            # 回傳 alerts_generated
            return ExecuteStrategyMonitoringCycleOutputDTO(
                success=True,
                alerts_generated=alerts_generated
            )
            
        except AlertNotFoundError:
            # 重新拋出，不需要轉換
            raise
        except Exception as e:
            logger.error(f"ExecuteStrategyMonitoringCycleUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"執行策略監督週期失敗: {str(e)}")


