from src.contexts.backtest.domain.errors.backtest_errors import BacktestDomainError


class TradeStateRequiredError(BacktestDomainError):
    def __init__(self, message: str = "TRADE_STATE_REQUIRED", details=None):
        super().__init__(message, details)

    @property
    def status_code(self) -> int:
        return 422

