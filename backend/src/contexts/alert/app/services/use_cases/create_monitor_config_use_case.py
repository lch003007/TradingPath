"""
create_monitor_config_use_case.py - 建立監督設定 Use Case
實作建立監督設定的業務邏輯
"""

from typing import Optional, List
from src.contexts.alert.app.dtos.create_monitor_config_dto import (
    CreateMonitorConfigInputDTO,
    CreateMonitorConfigOutputDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.repositories.monitor_config_repository import MonitorConfigRepository
from src.contexts.alert.domain.repositories.strategy_monitor_task_repository import StrategyMonitorTaskRepository
from src.contexts.alert.domain.entities.monitor_config import MonitorConfig
from src.contexts.alert.domain.entities.strategy_monitor_task import StrategyMonitorTask
from src.contexts.alert.domain.entities.value_objects.execution_frequency import ExecutionFrequency
from src.contexts.alert.domain.errors import MonitorConfigError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class StockPoolService:
    """
    股票池服務介面
    
    用於從 StockPool Context 取得股票池的 symbols
    實際實作應在 Infrastructure 層提供適配器
    """
    
    def get_stock_pool_symbols(self, pool_id: str, user_id: str) -> List[str]:
        """
        取得股票池的 symbols
        
        Args:
            pool_id: 股票池 ID
            user_id: 使用者 ID
            
        Returns:
            股票代碼列表
            
        Raises:
            Exception: 取得股票池 symbols 失敗
        """
        # TODO: 實際實作時需要調用 StockPool Context 的 ProvideStockPoolSnapshotUseCase
        # 這裡先拋出異常，提示需要實作
        raise NotImplementedError(
            "StockPoolService.get_stock_pool_symbols 需要實作。"
            "請在 Infrastructure 層提供適配器，調用 StockPool Context 的 ProvideStockPoolSnapshotUseCase。"
        )


class CreateMonitorConfigUseCase:
    """
    建立監督設定 Use Case
    
    流程：
    1. 接收監督設定
    2. 若提供 stock_pool_id → 讀取股票池並 snapshot 其 symbols
    3. 建立 MonitorConfig Entity
    4. 建立對應 StrategyMonitorTask
    5. 寫入 MonitorConfigRepository 與 StrategyMonitorTaskRepository
    6. 回傳 monitorConfigId
    
    錯誤：
    - AlertValidationError: 監督設定資料驗證失敗
    - AlertOperationError: 建立監督設定操作失敗
    """
    
    def __init__(
        self,
        monitor_config_repository: MonitorConfigRepository,
        strategy_monitor_task_repository: StrategyMonitorTaskRepository,
        stock_pool_service: Optional[StockPoolService] = None
    ):
        """
        初始化 CreateMonitorConfigUseCase
        
        Args:
            monitor_config_repository: 監督設定儲存庫
            strategy_monitor_task_repository: 策略監督任務儲存庫
            stock_pool_service: 股票池服務（可選，用於取得股票池 symbols）
        """
        self.monitor_config_repository = monitor_config_repository
        self.strategy_monitor_task_repository = strategy_monitor_task_repository
        self.stock_pool_service = stock_pool_service
    
    @handle_app_errors
    def execute(self, input_dto: CreateMonitorConfigInputDTO) -> CreateMonitorConfigOutputDTO:
        """
        執行建立監督設定流程
        
        Args:
            input_dto: 建立監督設定輸入 DTO
            
        Returns:
            CreateMonitorConfigOutputDTO: 建立監督設定輸出 DTO
            
        Raises:
            AlertValidationError: 監督設定資料驗證失敗
            AlertOperationError: 建立監督設定操作失敗
        """
        logger.info(f"CreateMonitorConfigUseCase.execute - 開始建立監督設定 user_id={input_dto.user_id} strategy_id={input_dto.strategy_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.user_id or not input_dto.user_id.strip():
                raise AlertValidationError("使用者 ID 不可為空")
            
            if not input_dto.strategy_id or not input_dto.strategy_id.strip():
                raise AlertValidationError("策略 ID 不可為空")
            
            if not input_dto.execution_frequency or not input_dto.execution_frequency.strip():
                raise AlertValidationError("執行頻率不可為空")
            
            # 驗證 symbols 與 stock_pool_id 至少其一存在
            symbols_list = input_dto.symbols or []
            stock_pool_id_str = input_dto.stock_pool_id.strip() if input_dto.stock_pool_id and input_dto.stock_pool_id.strip() else None
            
            if not symbols_list and not stock_pool_id_str:
                raise AlertValidationError("symbols 與 stock_pool_id 至少其一必須提供")
            
            # 建立 ExecutionFrequency 值物件
            try:
                execution_frequency = ExecutionFrequency.create(input_dto.execution_frequency)
            except ValueError as e:
                raise AlertValidationError(f"執行頻率格式不正確: {str(e)}")
            
            # 若提供 stock_pool_id → 讀取股票池並 snapshot 其 symbols
            snapshot_symbols = []
            if stock_pool_id_str:
                if self.stock_pool_service is None:
                    logger.warn("CreateMonitorConfigUseCase.execute - stock_pool_service 未提供，無法取得股票池 symbols")
                    raise AlertOperationError("股票池服務未配置，無法取得股票池 symbols")
                
                try:
                    snapshot_symbols = self.stock_pool_service.get_stock_pool_symbols(
                        pool_id=stock_pool_id_str,
                        user_id=input_dto.user_id
                    )
                    logger.info(f"CreateMonitorConfigUseCase.execute - 成功取得股票池 symbols pool_id={stock_pool_id_str} symbol_count={len(snapshot_symbols)}")
                except Exception as e:
                    logger.error(f"CreateMonitorConfigUseCase.execute - 取得股票池 symbols 失敗: {str(e)}")
                    raise AlertOperationError(f"取得股票池 symbols 失敗: {str(e)}")
            
            # 建立 MonitorConfig Entity
            try:
                monitor_config = MonitorConfig.create(
                    user_id=input_dto.user_id,
                    strategy_id=input_dto.strategy_id,
                    execution_frequency=execution_frequency,
                    symbols=symbols_list if symbols_list else None,
                    stock_pool_id=stock_pool_id_str
                )
                
                # 如果使用股票池，設定 snapshot
                if stock_pool_id_str and snapshot_symbols:
                    monitor_config.set_snapshot_stock_pool_symbols(snapshot_symbols)
                
                logger.info(f"CreateMonitorConfigUseCase.execute - 已建立 MonitorConfig entity monitor_config_id={monitor_config.monitor_config_id}")
            except MonitorConfigError as e:
                logger.error(f"CreateMonitorConfigUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise AlertValidationError(f"監督設定資料驗證失敗: {str(e)}")
            
            # 建立對應 StrategyMonitorTask
            try:
                strategy_monitor_task = StrategyMonitorTask.create(
                    monitor_config_id=monitor_config.monitor_config_id
                )
                logger.info(f"CreateMonitorConfigUseCase.execute - 已建立 StrategyMonitorTask entity task_id={strategy_monitor_task.task_id}")
            except ValueError as e:
                logger.error(f"CreateMonitorConfigUseCase.execute - 建立 StrategyMonitorTask 失敗: {str(e)}")
                raise AlertOperationError(f"建立策略監督任務失敗: {str(e)}")
            
            # 寫入 MonitorConfigRepository 與 StrategyMonitorTaskRepository
            try:
                saved_config = self.monitor_config_repository.save(monitor_config)
                saved_task = self.strategy_monitor_task_repository.save(strategy_monitor_task)
                
                logger.info(f"CreateMonitorConfigUseCase.execute - 成功儲存監督設定和任務 monitor_config_id={saved_config.monitor_config_id} task_id={saved_task.task_id}")
            except Exception as e:
                logger.error(f"CreateMonitorConfigUseCase.execute - 儲存失敗: {str(e)}")
                raise AlertOperationError(f"儲存監督設定失敗: {str(e)}")
            
            # 回傳 monitorConfigId
            return CreateMonitorConfigOutputDTO(
                monitor_config_id=saved_config.monitor_config_id,
                success=True
            )
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"CreateMonitorConfigUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"建立監督設定失敗: {str(e)}")


