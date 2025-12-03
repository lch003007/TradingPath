"""
strategy_language_app_errors.py - StrategyLanguage Context Application 層錯誤
定義 Use Case 專用的錯誤類別
"""

from src.shared.errors.app_error.app_error import AppError


class StrategyLanguageAppError(AppError):
    """
    StrategyLanguage Application 錯誤基底類別
    所有 StrategyLanguage 相關的應用層錯誤都繼承此類別
    """
    pass


class StrategyLogicTreeError(StrategyLanguageAppError):
    """
    策略邏輯樹錯誤
    用於邏輯樹建立、驗證相關的錯誤
    """
    pass


class StrategyGroupManagementError(StrategyLanguageAppError):
    """
    策略群組管理錯誤
    用於策略群組新增、更新相關的錯誤
    """
    pass


class StrategyOperatorParsingError(StrategyLanguageAppError):
    """
    策略運算子解析錯誤
    用於運算子字串解析失敗的錯誤
    """
    pass


class StrategyOperandParsingError(StrategyLanguageAppError):
    """
    策略運算元解析錯誤
    用於運算元字串解析失敗的錯誤
    """
    pass


class StrategyIntegrityValidationError(StrategyLanguageAppError):
    """
    策略完整性驗證錯誤
    用於策略結構驗證失敗的錯誤
    """
    pass


class StrategyConditionEvaluationError(StrategyLanguageAppError):
    """
    策略條件評估錯誤
    用於條件評估失敗的錯誤
    """
    pass


class StrategyDefinitionError(StrategyLanguageAppError):
    """
    策略定義錯誤
    用於策略建立、更新相關的錯誤
    """
    pass


class StrategyNotFoundError(StrategyDefinitionError):
    """
    策略不存在錯誤
    用於查詢策略時找不到對應策略的錯誤
    """
    pass


