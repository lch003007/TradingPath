"""
batch_push_alert_notification_use_case.py - 批次推送警報通知 Use Case
實作批次推送警報通知的業務邏輯
"""

from src.contexts.alert.app.dtos.batch_push_alert_notification_dto import (
    BatchPushAlertNotificationInputDTO,
    BatchPushAlertNotificationOutputDTO
)
from src.contexts.alert.app.errors import AlertValidationError, AlertOperationError
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.contexts.alert.domain.entities.value_objects.alert_notification_message import AlertNotificationMessage
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors
from .push_alert_notification_use_case import NotificationService


class BatchPushAlertNotificationUseCase:
    """
    批次推送警報通知 Use Case
    
    流程：
    1. 接收多筆 AlertNotificationMessage
    2. 批次推送通知（減少瓶頸）
    
    錯誤：
    - AlertValidationError: 通知資料驗證失敗
    - AlertOperationError: 批次推送通知操作失敗
    """
    
    def __init__(self, notification_service: NotificationService):
        """
        初始化 BatchPushAlertNotificationUseCase
        
        Args:
            notification_service: 通知服務
        """
        self.notification_service = notification_service
    
    @handle_app_errors
    def execute(self, input_dto: BatchPushAlertNotificationInputDTO) -> BatchPushAlertNotificationOutputDTO:
        """
        執行批次推送警報通知流程
        
        Args:
            input_dto: 批次推送警報通知輸入 DTO
            
        Returns:
            BatchPushAlertNotificationOutputDTO: 批次推送警報通知輸出 DTO
            
        Raises:
            AlertValidationError: 通知資料驗證失敗
            AlertOperationError: 批次推送通知操作失敗
        """
        logger.info(f"BatchPushAlertNotificationUseCase.execute - 開始批次推送警報通知 notification_count={len(input_dto.notifications)}")
        
        try:
            # 驗證輸入資料
            if not input_dto.notifications or len(input_dto.notifications) == 0:
                raise AlertValidationError("通知列表不可為空")
            
            # 轉換為 AlertNotificationMessage 值物件列表
            notification_messages = []
            for notification_dto in input_dto.notifications:
                try:
                    # 驗證單筆通知資料
                    if not notification_dto.monitor_config_id or not notification_dto.monitor_config_id.strip():
                        raise AlertValidationError("監督設定 ID 不可為空")
                    
                    if not notification_dto.strategy_id or not notification_dto.strategy_id.strip():
                        raise AlertValidationError("策略 ID 不可為空")
                    
                    if not notification_dto.symbol or not notification_dto.symbol.strip():
                        raise AlertValidationError("股票代碼不可為空")
                    
                    if not notification_dto.signal_type or not notification_dto.signal_type.strip():
                        raise AlertValidationError("訊號類型不可為空")
                    
                    if not notification_dto.message or not notification_dto.message.strip():
                        raise AlertValidationError("通知訊息不可為空")
                    
                    if notification_dto.price <= 0:
                        raise AlertValidationError("股票價格必須大於 0")
                    
                    # 建立 SignalType 值物件
                    signal_type = SignalType.create(notification_dto.signal_type)
                    
                    # 建立 AlertNotificationMessage 值物件
                    notification_message = AlertNotificationMessage.create(
                        monitor_config_id=notification_dto.monitor_config_id,
                        strategy_id=notification_dto.strategy_id,
                        symbol=notification_dto.symbol,
                        signal_type=signal_type,
                        message=notification_dto.message,
                        price=notification_dto.price
                    )
                    
                    notification_messages.append(notification_message)
                    
                except ValueError as e:
                    logger.error(f"BatchPushAlertNotificationUseCase.execute - 單筆通知資料驗證失敗: {str(e)}")
                    raise AlertValidationError(f"通知資料驗證失敗: {str(e)}")
            
            logger.info(f"BatchPushAlertNotificationUseCase.execute - 已建立 {len(notification_messages)} 筆通知訊息")
            
            # 批次推送通知（減少瓶頸）
            try:
                # TODO: 實際實作時，NotificationService 應該提供 batch_push_notifications 方法
                # 這裡先使用單筆推送的方式（實際實作時應改為批次推送）
                success_count = 0
                for message in notification_messages:
                    try:
                        success = self.notification_service.push_notification(message)
                        if success:
                            success_count += 1
                    except Exception as e:
                        logger.warn(f"BatchPushAlertNotificationUseCase.execute - 單筆通知推送失敗: {str(e)}")
                        # 繼續處理其他通知，不中斷整個批次
                
                if success_count == 0:
                    raise AlertOperationError("所有通知推送失敗")
                
                logger.info(f"BatchPushAlertNotificationUseCase.execute - 成功推送 {success_count}/{len(notification_messages)} 筆通知")
            except Exception as e:
                logger.error(f"BatchPushAlertNotificationUseCase.execute - 批次推送通知失敗: {str(e)}")
                raise AlertOperationError(f"批次推送通知失敗: {str(e)}")
            
            return BatchPushAlertNotificationOutputDTO(success=True)
            
        except (AlertValidationError, AlertOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"BatchPushAlertNotificationUseCase.execute - 未預期的錯誤: {str(e)}")
            raise AlertOperationError(f"批次推送警報通知失敗: {str(e)}")


