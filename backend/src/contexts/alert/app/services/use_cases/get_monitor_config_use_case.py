"""
get_monitor_config_use_case.py - 取得監督設定 Use Case
實作取得監督設定的業務邏輯
"""

from src.contexts.alert.app.dtos.get_monitor_config_dto import (
    GetMonitorConfigInputDTO,
    GetMonitorConfigOutputDTO,
    MonitorConfigDTO
)
from src.contexts.alert.app.errors import AlertNotFoundError, AlertOperationError
from src.contexts.alert.domain.repositories.monitor_config_repository import MonitorConfigRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetMonitorConfigUseCase:
    """
    取得監督設定 Use Case
    
    流程：
    1. 依 monitorConfigId 讀取設定
    2. 回傳 MonitorConfig
    
    錯誤：
    - AlertNotFoundError: 監督設定不存在
    - AlertOperationError: 取得監督設定操作失敗
    """
    
    def __init__(self, monitor_config_repository: MonitorConfigRepository):
        """
        初始化 GetMonitorConfigUseCase
        
        Args:
            monitor_config_repository: 監督設定儲存庫
        """
        self.monitor_config_repository = monitor_config_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetMonitorConfigInputDTO) -> GetMonitorConfigOutputDTO:
        """
        執行取得監督設定流程
        
        Args:
            input_dto: 取得監督設定輸入 DTO
            
        Returns:
            GetMonitorConfigOutputDTO: 取得監督設定輸出 DTO
            
        Raises:
            AlertNotFoundError: 監督設定不存在
            AlertOperationError: 取得監督設定操作失敗
        """
        logger.info(f"GetMonitorConfigUseCase.execute - 開始取得監督設定 monitor_config_id={input_dto.monitor_config_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.monitor_config_id or not input_dto.monitor_config_id.strip():
                raise AlertNotFoundError("監督設定 ID 不可為空")
            
            # 依 monitorConfigId 讀取設定
            monitor_config = self.monitor_config_repository.find_by_id(input_dto.monitor_config_id)
            
            if monitor_config is None:
                logger.warn(f"GetMonitorConfigUseCase.execute - 找不到監督設定 monitor_config_id={input_dto.monitor_config_id}")
                raise AlertNotFoundError(f"找不到監督設定: {input_dto.monitor_config_id}")
            
            logger.info(f"GetMonitorConfigUseCase.execute - 成功取得監督設定 monitor_config_id={monitor_config.monitor_config_id}")
            
            # 將 Domain Entity 轉換為 DTO
            config_dto = MonitorConfigDTO(
                monitor_config_id=monitor_config.monitor_config_id,
                user_id=monitor_config.user_id,
                strategy_id=monitor_config.strategy_id,
                symbols=monitor_config.symbols,
                stock_pool_id=monitor_config.stock_pool_id,
                snapshot_stock_pool_symbols=monitor_config.snapshot_stock_pool_symbols,
                execution_frequency=str(monitor_config.execution_frequency)
            )
            
            # 回傳 MonitorConfig
            return GetMonitorConfigOutputDTO(config=config_dto)
            
        except AlertNotFoundError:
            # 重新拋出，不需要轉換
            raise
        except Exception as e:
            logger.error(f"GetMonitorConfigUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"取得監督設定失敗: {str(e)}")


