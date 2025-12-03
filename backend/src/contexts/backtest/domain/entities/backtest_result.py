"""
backtest_result.py - BacktestResult 實體
定義回測結果摘要領域實體和業務邏輯
"""

from dataclasses import dataclass
from typing import Optional

from src.contexts.backtest.domain.errors.backtest_errors import BacktestResultError


@dataclass
class BacktestResult:
    """
    BacktestResult 領域實體
    
    回測結果摘要，包含勝率、最大回撤、總報酬率等關鍵指標
    封裝回測結果的業務邏輯和狀態變更
    
    責任：
    - 管理回測結果的基本資訊
    - 驗證回測結果資料的合法性
    - 提供回測結果的操作方法
    
    使用場景：
    - 回測引擎計算回測結果時
    - 查詢回測結果時
    - 比較不同回測結果時
    """
    backtest_id: str
    win_rate: float
    max_drawdown: float
    total_return: float
    
    @staticmethod
    def create(
        backtest_id: str,
        win_rate: float,
        max_drawdown: float,
        total_return: float
    ) -> "BacktestResult":
        """
        建立新的回測結果實體
        
        Args:
            backtest_id: 回測任務 ID
            win_rate: 勝率（0.0 到 1.0 之間）
            max_drawdown: 最大回撤（必須 >= 0）
            total_return: 總報酬率（可以是負數）
            
        Returns:
            新的 BacktestResult 實體
            
        Raises:
            BacktestResultError: 回測結果資料不合法
        """
        # 驗證回測任務 ID
        if not backtest_id or not backtest_id.strip():
            raise BacktestResultError("Backtest ID cannot be empty")
        
        # 驗證勝率（應該在 0.0 到 1.0 之間）
        if win_rate < 0.0 or win_rate > 1.0:
            raise BacktestResultError(f"Win rate must be between 0.0 and 1.0, got {win_rate}")
        
        # 驗證最大回撤
        if max_drawdown < 0:
            raise BacktestResultError(f"Max drawdown must be greater than or equal to 0, got {max_drawdown}")
        
        return BacktestResult(
            backtest_id=backtest_id.strip(),
            win_rate=win_rate,
            max_drawdown=max_drawdown,
            total_return=total_return
        )
    
    def get_win_rate_percentage(self) -> float:
        """
        取得勝率百分比
        
        Returns:
            勝率百分比（0.0 到 100.0 之間）
        """
        return self.win_rate * 100.0
    
    def is_profitable(self) -> bool:
        """
        判斷是否獲利
        
        Returns:
            True 如果總報酬率 > 0，否則為 False
        """
        return self.total_return > 0

