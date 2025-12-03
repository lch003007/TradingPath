"""
update_monitor_config_use_case.py - 更新監督設定 Use Case
實作更新監督設定的業務邏輯
"""

from typing import Optional
from src.contexts.alert.app.dtos.update_monitor_config_dto import (
    UpdateMonitorConfigInputDTO,
    UpdateMonitorConfigOutputDTO
)
from src.contexts.alert.app.errors import AlertNotFoundError, AlertValidationError, AlertOperationError
from src.contexts.alert.domain.repositories.monitor_config_repository import MonitorConfigRepository
from src.contexts.alert.domain.repositories.strategy_monitor_task_repository import StrategyMonitorTaskRepository
from src.contexts.alert.domain.entities.value_objects.execution_frequency import ExecutionFrequency
from src.contexts.alert.domain.errors import MonitorConfigError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors
from .create_monitor_config_use_case import StockPoolService


class UpdateMonitorConfigUseCase:
    """
    更新監督設定 Use Case
    
    流程：
    1. 讀取舊 MonitorConfig
    2. 更新其 symbols / stockPoolId / snapshot / executionFrequency
    3. 若 symbols 來源改變可能重建 StrategyMonitorTask
    4. 寫入 Repository
    
    錯誤：
    - AlertNotFoundError: 監督設定不存在
    - AlertValidationError: 監督設定資料驗證失敗
    - AlertOperationError: 更新監督設定操作失敗
    """
    
    def __init__(
        self,
        monitor_config_repository: MonitorConfigRepository,
        strategy_monitor_task_repository: StrategyMonitorTaskRepository,
        stock_pool_service: Optional[StockPoolService] = None
    ):
        """
        初始化 UpdateMonitorConfigUseCase
        
        Args:
            monitor_config_repository: 監督設定儲存庫
            strategy_monitor_task_repository: 策略監督任務儲存庫
            stock_pool_service: 股票池服務（可選，用於取得股票池 symbols）
        """
        self.monitor_config_repository = monitor_config_repository
        self.strategy_monitor_task_repository = strategy_monitor_task_repository
        self.stock_pool_service = stock_pool_service
    
    @handle_app_errors
    def execute(self, input_dto: UpdateMonitorConfigInputDTO) -> UpdateMonitorConfigOutputDTO:
        """
        執行更新監督設定流程
        
        Args:
            input_dto: 更新監督設定輸入 DTO
            
        Returns:
            UpdateMonitorConfigOutputDTO: 更新監督設定輸出 DTO
            
        Raises:
            AlertNotFoundError: 監督設定不存在
            AlertValidationError: 監督設定資料驗證失敗
            AlertOperationError: 更新監督設定操作失敗
        """
        logger.info(f"UpdateMonitorConfigUseCase.execute - 開始更新監督設定 monitor_config_id={input_dto.monitor_config_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.monitor_config_id or not input_dto.monitor_config_id.strip():
                raise AlertNotFoundError("監督設定 ID 不可為空")
            
            # 讀取舊 MonitorConfig
            monitor_config = self.monitor_config_repository.find_by_id(input_dto.monitor_config_id)
            
            if monitor_config is None:
                logger.warn(f"UpdateMonitorConfigUseCase.execute - 找不到監督設定 monitor_config_id={input_dto.monitor_config_id}")
                raise AlertNotFoundError(f"找不到監督設定: {input_dto.monitor_config_id}")
            
            # 記錄原始狀態
            original_uses_stock_pool = monitor_config.uses_stock_pool()
            original_stock_pool_id = monitor_config.stock_pool_id
            
            # 更新其 symbols / stockPoolId / snapshot / executionFrequency
            try:
                # 更新 symbols（如果提供）
                if input_dto.symbols is not None:
                    monitor_config.update_symbols(input_dto.symbols)
                    logger.info(f"UpdateMonitorConfigUseCase.execute - 已更新 symbols symbol_count={len(input_dto.symbols)}")
                
                # 更新 stock_pool_id（如果提供）
                if input_dto.stock_pool_id is not None:
                    new_stock_pool_id = input_dto.stock_pool_id.strip() if input_dto.stock_pool_id.strip() else None
                    
                    # 如果 stock_pool_id 改變，需要重新取得 snapshot
                    if new_stock_pool_id != original_stock_pool_id:
                        monitor_config.update_stock_pool_id(new_stock_pool_id)
                        
                        # 如果新的 stock_pool_id 不為空，取得新的 snapshot
                        if new_stock_pool_id:
                            if self.stock_pool_service is None:
                                logger.warn("UpdateMonitorConfigUseCase.execute - stock_pool_service 未提供，無法取得股票池 symbols")
                                raise AlertOperationError("股票池服務未配置，無法取得股票池 symbols")
                            
                            try:
                                snapshot_symbols = self.stock_pool_service.get_stock_pool_symbols(
                                    pool_id=new_stock_pool_id,
                                    user_id=monitor_config.user_id
                                )
                                monitor_config.set_snapshot_stock_pool_symbols(snapshot_symbols)
                                logger.info(f"UpdateMonitorConfigUseCase.execute - 已更新股票池 snapshot pool_id={new_stock_pool_id} symbol_count={len(snapshot_symbols)}")
                            except Exception as e:
                                logger.error(f"UpdateMonitorConfigUseCase.execute - 取得股票池 symbols 失敗: {str(e)}")
                                raise AlertOperationError(f"取得股票池 symbols 失敗: {str(e)}")
                    else:
                        monitor_config.update_stock_pool_id(new_stock_pool_id)
                        logger.info(f"UpdateMonitorConfigUseCase.execute - 已更新 stock_pool_id stock_pool_id={new_stock_pool_id}")
                
                # 更新 execution_frequency（如果提供）
                if input_dto.execution_frequency is not None:
                    try:
                        new_frequency = ExecutionFrequency.create(input_dto.execution_frequency)
                        monitor_config.update_execution_frequency(new_frequency)
                        logger.info(f"UpdateMonitorConfigUseCase.execute - 已更新 execution_frequency frequency={input_dto.execution_frequency}")
                    except ValueError as e:
                        raise AlertValidationError(f"執行頻率格式不正確: {str(e)}")
                
            except MonitorConfigError as e:
                logger.error(f"UpdateMonitorConfigUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise AlertValidationError(f"監督設定資料驗證失敗: {str(e)}")
            
            # 若 symbols 來源改變可能重建 StrategyMonitorTask
            # 注意：這裡的邏輯可能需要根據業務需求調整
            # 如果從 symbols 切換到 stock_pool 或反之，可能需要重建任務
            current_uses_stock_pool = monitor_config.uses_stock_pool()
            if original_uses_stock_pool != current_uses_stock_pool:
                logger.info(f"UpdateMonitorConfigUseCase.execute - symbols 來源改變，可能需要重建 StrategyMonitorTask")
                # 這裡可以選擇重建任務或保持現有任務
                # 根據業務需求決定
            
            # 寫入 Repository
            try:
                saved_config = self.monitor_config_repository.save(monitor_config)
                logger.info(f"UpdateMonitorConfigUseCase.execute - 成功更新監督設定 monitor_config_id={saved_config.monitor_config_id}")
            except Exception as e:
                logger.error(f"UpdateMonitorConfigUseCase.execute - 儲存失敗: {str(e)}")
                raise AlertOperationError(f"更新監督設定失敗: {str(e)}")
            
            return UpdateMonitorConfigOutputDTO(success=True)
            
        except (AlertNotFoundError, AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"UpdateMonitorConfigUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"更新監督設定失敗: {str(e)}")


