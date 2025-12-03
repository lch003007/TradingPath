"""
write_alert_log_use_case.py - 寫入警報日誌 Use Case
實作寫入警報日誌的業務邏輯
"""

from datetime import datetime
from src.contexts.alert.app.dtos.write_alert_log_dto import (
    WriteAlertLogInputDTO,
    WriteAlertLogOutputDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.repositories.alert_log_repository import AlertLogRepository
from src.contexts.alert.domain.entities.alert_log import AlertLog
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class WriteAlertLogUseCase:
    """
    寫入警報日誌 Use Case
    
    流程：
    1. 接收 StrategySignal
    2. 建立 AlertLog 包含 price
    3. 寫入 AlertLogRepository
    
    錯誤：
    - AlertValidationError: 警報日誌資料驗證失敗
    - AlertOperationError: 寫入警報日誌操作失敗
    """
    
    def __init__(self, alert_log_repository: AlertLogRepository):
        """
        初始化 WriteAlertLogUseCase
        
        Args:
            alert_log_repository: 警報日誌儲存庫
        """
        self.alert_log_repository = alert_log_repository
    
    @handle_app_errors
    def execute(self, input_dto: WriteAlertLogInputDTO) -> WriteAlertLogOutputDTO:
        """
        執行寫入警報日誌流程
        
        Args:
            input_dto: 寫入警報日誌輸入 DTO
            
        Returns:
            WriteAlertLogOutputDTO: 寫入警報日誌輸出 DTO
            
        Raises:
            AlertValidationError: 警報日誌資料驗證失敗
            AlertOperationError: 寫入警報日誌操作失敗
        """
        logger.info(f"WriteAlertLogUseCase.execute - 開始寫入警報日誌 monitor_config_id={input_dto.monitor_config_id} symbol={input_dto.symbol}")
        
        try:
            # 驗證輸入資料
            if not input_dto.monitor_config_id or not input_dto.monitor_config_id.strip():
                raise AlertValidationError("監督設定 ID 不可為空")
            
            if not input_dto.strategy_id or not input_dto.strategy_id.strip():
                raise AlertValidationError("策略 ID 不可為空")
            
            if not input_dto.symbol or not input_dto.symbol.strip():
                raise AlertValidationError("股票代碼不可為空")
            
            if not input_dto.signal_type or not input_dto.signal_type.strip():
                raise AlertValidationError("訊號類型不可為空")
            
            if input_dto.price <= 0:
                raise AlertValidationError("股票價格必須大於 0")
            
            # 建立 SignalType 值物件
            try:
                signal_type = SignalType.create(input_dto.signal_type)
            except ValueError as e:
                raise AlertValidationError(f"訊號類型格式不正確: {str(e)}")
            
            # 建立 AlertLog 包含 price
            try:
                alert_log = AlertLog.create(
                    monitor_config_id=input_dto.monitor_config_id,
                    strategy_id=input_dto.strategy_id,
                    symbol=input_dto.symbol,
                    signal_type=signal_type,
                    price=input_dto.price,
                    timestamp=input_dto.timestamp,
                    alert_id=input_dto.alert_id if input_dto.alert_id else None
                )
                logger.info(f"WriteAlertLogUseCase.execute - 已建立 AlertLog entity alert_id={alert_log.alert_id}")
            except ValueError as e:
                logger.error(f"WriteAlertLogUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise AlertValidationError(f"警報日誌資料驗證失敗: {str(e)}")
            
            # 寫入 AlertLogRepository
            try:
                saved_alert = self.alert_log_repository.save(alert_log)
                logger.info(f"WriteAlertLogUseCase.execute - 成功寫入警報日誌 alert_id={saved_alert.alert_id}")
            except Exception as e:
                logger.error(f"WriteAlertLogUseCase.execute - 儲存失敗: {str(e)}")
                raise AlertOperationError(f"寫入警報日誌失敗: {str(e)}")
            
            return WriteAlertLogOutputDTO(success=True)
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"WriteAlertLogUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"寫入警報日誌失敗: {str(e)}")

