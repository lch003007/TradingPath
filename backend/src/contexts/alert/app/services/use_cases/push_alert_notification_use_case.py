"""
push_alert_notification_use_case.py - 推送警報通知 Use Case
實作推送警報通知的業務邏輯
"""

from src.contexts.alert.app.dtos.push_alert_notification_dto import (
    PushAlertNotificationInputDTO,
    PushAlertNotificationOutputDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.contexts.alert.domain.entities.value_objects.alert_notification_message import AlertNotificationMessage
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class NotificationService:
    """
    通知服務介面
    
    用於推送警報通知
    實際實作應在 Infrastructure 層提供適配器
    """
    
    def push_notification(self, message: AlertNotificationMessage) -> bool:
        """
        推送單筆通知
        
        Args:
            message: 警報通知訊息值物件
            
        Returns:
            是否推送成功
            
        Raises:
            Exception: 推送通知失敗
        """
        # TODO: 實際實作時需要調用通知服務（如 Firebase、APNs 等）
        # 這裡先拋出異常，提示需要實作
        raise NotImplementedError(
            "NotificationService.push_notification 需要實作。"
            "請在 Infrastructure 層提供適配器，調用實際的通知服務。"
        )


class PushAlertNotificationUseCase:
    """
    推送警報通知 Use Case
    
    流程：
    1. 接收 AlertNotificationMessage
    2. 推送通知（單筆）
    
    錯誤：
    - AlertValidationError: 通知資料驗證失敗
    - AlertOperationError: 推送通知操作失敗
    """
    
    def __init__(self, notification_service: NotificationService):
        """
        初始化 PushAlertNotificationUseCase
        
        Args:
            notification_service: 通知服務
        """
        self.notification_service = notification_service
    
    @handle_app_errors
    def execute(self, input_dto: PushAlertNotificationInputDTO) -> PushAlertNotificationOutputDTO:
        """
        執行推送警報通知流程
        
        Args:
            input_dto: 推送警報通知輸入 DTO
            
        Returns:
            PushAlertNotificationOutputDTO: 推送警報通知輸出 DTO
            
        Raises:
            AlertValidationError: 通知資料驗證失敗
            AlertOperationError: 推送通知操作失敗
        """
        logger.info(f"PushAlertNotificationUseCase.execute - 開始推送警報通知 monitor_config_id={input_dto.monitor_config_id} symbol={input_dto.symbol}")
        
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
            
            if not input_dto.message or not input_dto.message.strip():
                raise AlertValidationError("通知訊息不可為空")
            
            if input_dto.price <= 0:
                raise AlertValidationError("股票價格必須大於 0")
            
            # 建立 SignalType 值物件
            try:
                signal_type = SignalType.create(input_dto.signal_type)
            except ValueError as e:
                raise AlertValidationError(f"訊號類型格式不正確: {str(e)}")
            
            # 建立 AlertNotificationMessage 值物件
            try:
                notification_message = AlertNotificationMessage.create(
                    monitor_config_id=input_dto.monitor_config_id,
                    strategy_id=input_dto.strategy_id,
                    symbol=input_dto.symbol,
                    signal_type=signal_type,
                    message=input_dto.message,
                    price=input_dto.price
                )
                logger.info(f"PushAlertNotificationUseCase.execute - 已建立 AlertNotificationMessage")
            except ValueError as e:
                logger.error(f"PushAlertNotificationUseCase.execute - Domain 層驗證錯誤: {str(e)}")
                raise AlertValidationError(f"通知訊息資料驗證失敗: {str(e)}")
            
            # 推送通知（單筆）
            try:
                success = self.notification_service.push_notification(notification_message)
                
                if not success:
                    raise AlertOperationError("推送通知失敗")
                
                logger.info(f"PushAlertNotificationUseCase.execute - 成功推送警報通知 symbol={input_dto.symbol}")
            except Exception as e:
                logger.error(f"PushAlertNotificationUseCase.execute - 推送通知失敗: {str(e)}")
                raise AlertOperationError(f"推送通知失敗: {str(e)}")
            
            return PushAlertNotificationOutputDTO(success=True)
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"PushAlertNotificationUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"推送警報通知失敗: {str(e)}")


