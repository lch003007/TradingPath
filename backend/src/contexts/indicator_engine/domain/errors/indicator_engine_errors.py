"""
indicator_engine_errors.py - IndicatorEngine Context 專屬錯誤
使用共用的錯誤系統，定義 IndicatorEngine 相關的業務錯誤
"""

from src.shared.errors.domain_error import DomainError


class IndicatorEngineDomainError(DomainError):
    """
    IndicatorEngine Domain 錯誤基底類別
    所有 IndicatorEngine 相關的業務錯誤都繼承此類別
    """
    pass


class IndicatorCalculationError(IndicatorEngineDomainError):
    """
    技術指標計算錯誤
    
    用途：技術指標計算失敗（例如參數不合法、計算過程出錯）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Indicator calculation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class DerivedFieldExpressionError(IndicatorEngineDomainError):
    """
    衍生欄位表達式錯誤
    
    用途：衍生欄位表達式解析或計算失敗（例如表達式語法錯誤、變數不存在）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Derived field expression error", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class DynamicFieldUpdateError(IndicatorEngineDomainError):
    """
    動態欄位更新錯誤
    
    用途：動態欄位更新失敗（例如欄位值不合法、更新規則違反）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Dynamic field update failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422




