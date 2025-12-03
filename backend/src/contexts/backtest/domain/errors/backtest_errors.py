"""
backtest_errors.py - Backtest Context Domain 層錯誤
定義回測領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class BacktestDomainError(DomainError):
    """
    BacktestDomainError - 回測領域錯誤基底類別
    
    所有回測相關的領域錯誤都繼承此類別
    """
    pass


class BacktestExecutionError(BacktestDomainError):
    """
    BacktestExecutionError - 回測執行錯誤
    
    用途：回測執行過程中的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Backtest execution error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class InsufficientCapitalError(BacktestDomainError):
    """
    InsufficientCapitalError - 資金不足錯誤
    
    用途：當回測執行時資金不足時的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Insufficient capital", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class InvalidOrderError(BacktestDomainError):
    """
    InvalidOrderError - 無效訂單錯誤
    
    用途：當訂單資料不合法時的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Invalid order", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


# 實體特定的錯誤類別
class BacktestTaskError(BacktestDomainError):
    """
    BacktestTaskError - 回測任務錯誤
    
    用途：回測任務相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Backtest task error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class PositionSnapshotError(BacktestDomainError):
    """
    PositionSnapshotError - 持倉快照錯誤
    
    用途：持倉快照相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Position snapshot error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class TradeRecordError(BacktestDomainError):
    """
    TradeRecordError - 交易紀錄錯誤
    
    用途：交易紀錄相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Trade record error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class EquityCurvePointError(BacktestDomainError):
    """
    EquityCurvePointError - 資金曲線點錯誤
    
    用途：資金曲線點相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Equity curve point error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class BacktestResultError(BacktestDomainError):
    """
    BacktestResultError - 回測結果錯誤
    
    用途：回測結果相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Backtest result error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class BacktestHistoryError(BacktestDomainError):
    """
    BacktestHistoryError - 回測歷史紀錄錯誤
    
    用途：回測歷史紀錄相關的業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    def __init__(self, message: str = "Backtest history error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422

