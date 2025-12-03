"""
indicator_engine_app_errors.py - IndicatorEngine Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class IndicatorEngineAppError(AppError):
    """
    IndicatorEngine Application 錯誤基底類別
    所有 IndicatorEngine 相關的應用層錯誤都繼承此類別
    """
    pass


class IndicatorCalculationError(IndicatorEngineAppError):
    """
    技術指標計算錯誤
    
    用途：技術指標計算失敗（例如參數不合法、計算過程出錯、缺少 K 線資料）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Indicator calculation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class DerivedFieldCalculationError(IndicatorEngineAppError):
    """
    衍生欄位計算錯誤
    
    用途：衍生欄位計算失敗（例如表達式語法錯誤、變數不存在、缺少資料）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Derived field calculation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class DynamicFieldUpdateError(IndicatorEngineAppError):
    """
    動態欄位更新錯誤
    
    用途：動態欄位更新失敗（例如欄位值不合法、更新規則違反、回測規則錯誤）
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Dynamic field update failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class IndicatorCacheError(IndicatorEngineAppError):
    """
    指標快取錯誤
    
    用途：指標快取操作失敗（例如快取 key 不合法、快取操作失敗）
    狀態碼：500 Internal Server Error
    """
    
    def __init__(self, message: str = "Indicator cache operation failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 500








