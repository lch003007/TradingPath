"""
alert_errors.py - Alert Context Domain 層錯誤
定義警報領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class AlertDomainError(DomainError):
    """
    AlertDomainError - 警報領域錯誤基底類別
    
    所有警報相關的領域錯誤都繼承此類別
    """
    pass


class MonitorConfigError(AlertDomainError):
    """
    MonitorConfigError - 監督設定錯誤
    
    用途：監督設定相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Monitor config error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class StrategyMonitorError(AlertDomainError):
    """
    StrategyMonitorError - 策略監督錯誤
    
    用途：策略監督相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Strategy monitor error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class SignalEvaluationError(AlertDomainError):
    """
    SignalEvaluationError - 訊號評估錯誤
    
    用途：策略訊號評估相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Signal evaluation error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class AlertLoggingError(AlertDomainError):
    """
    AlertLoggingError - 警報日誌錯誤
    
    用途：警報日誌相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Alert logging error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class AlertNotificationError(AlertDomainError):
    """
    AlertNotificationError - 警報通知錯誤
    
    用途：警報通知相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Alert notification error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


