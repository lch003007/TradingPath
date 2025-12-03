"""
strategy_language_errors.py - StrategyLanguage Context Domain 層錯誤
定義策略語言領域專用的錯誤類別
"""

from src.shared.errors.domain_error.domain_error import DomainError


class StrategyDomainError(DomainError):
    """
    StrategyDomainError - 策略領域錯誤基底類別
    
    所有策略語言相關的領域錯誤都繼承此類別
    用途：策略領域業務邏輯錯誤
    狀態碼：422 Unprocessable Entity
    """
    pass


class InvalidOperatorError(StrategyDomainError):
    """
    InvalidOperatorError - 無效運算子錯誤
    
    用途：運算子不合法或不受支援
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Invalid operator", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class OperandParsingError(StrategyDomainError):
    """
    OperandParsingError - 運算元解析錯誤
    
    用途：運算元無法解析或格式不正確
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Operand parsing failed", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class StrategyIntegrityError(StrategyDomainError):
    """
    StrategyIntegrityError - 策略完整性錯誤
    
    用途：策略資料不完整或違反業務規則
    狀態碼：422 Unprocessable Entity
    """
    
    def __init__(self, message: str = "Strategy integrity violation", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 422


class StrategyNotFoundError(StrategyDomainError):
    """
    StrategyNotFoundError - 策略不存在錯誤
    
    用途：找不到指定的策略
    狀態碼：404 Not Found
    """
    
    def __init__(self, message: str = "Strategy not found", details=None):
        super().__init__(message, details)
    
    @property
    def status_code(self) -> int:
        return 404








