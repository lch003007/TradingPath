"""
backtest_task.py - BacktestTask 實體
定義回測任務領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from src.contexts.backtest.domain.errors.backtest_errors import BacktestTaskError


@dataclass
class BacktestTask:
    """
    BacktestTask 領域實體（Aggregate Root 聚合根）
    
    一次完整逐K回測任務設定，資金池統一使用 UserCapitalPool。
    封裝回測任務的業務邏輯和狀態變更
    
    此實體為聚合根（Aggregate Root），負責：
    - 管理整個回測聚合的一致性邊界
    - 維護回測任務及其相關實體（PositionSnapshot, TradeRecord, EquityCurvePoint, BacktestResult）的不變條件
    - 作為外部訪問回測聚合的唯一入口點
    
    責任：
    - 管理回測任務的基本資訊
    - 驗證回測任務資料的合法性
    - 確保回測任務的不變條件（invariants）
    - 提供回測任務的操作方法
    - 維護聚合內所有實體的一致性
    
    不變條件（Invariants）：
    - strategyId 不可為空
    - startDate <= endDate
    
    聚合關係：
    - BacktestTask (Aggregate Root)
      - PositionSnapshot (通過 backtest_id 關聯)
      - TradeRecord (通過 backtest_id 關聯)
      - EquityCurvePoint (通過 backtest_id 關聯)
      - BacktestResult (通過 backtest_id 關聯，1:1 關係)
    
    使用場景：
    - 使用者建立回測任務時
    - 回測引擎讀取回測任務設定時
    - 回測服務根據任務執行回測時
    """
    backtest_id: int
    strategy_id: int
    user_capital_pool_id: int
    start_date: date
    end_date: date
    
    @staticmethod
    def create(
        strategy_id: int,
        user_capital_pool_id: int,
        start_date: date,
        end_date: date,
        backtest_id: Optional[int] = None
    ) -> "BacktestTask":
        """
        建立新的回測任務實體
        
        Args:
            strategy_id: 策略 ID（必填，整數）
            user_capital_pool_id: 使用者資金池 ID（必填，整數）
            start_date: 回測開始日期
            end_date: 回測結束日期
            backtest_id: 回測任務 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 BacktestTask 實體
            
        Raises:
            BacktestTaskError: 回測任務資料不合法
        """
        # 驗證策略 ID（不變條件：strategyId 不可為空）
        if strategy_id is None or strategy_id <= 0:
            raise BacktestTaskError("Strategy ID must be a positive integer")
        
        # 驗證使用者資金池 ID
        if user_capital_pool_id is None or user_capital_pool_id <= 0:
            raise BacktestTaskError("User capital pool ID must be a positive integer")
        
        # 驗證日期範圍（不變條件：startDate <= endDate）
        if start_date > end_date:
            raise BacktestTaskError(
                f"Start date ({start_date}) must be less than or equal to end date ({end_date})"
            )
        
        # 驗證 backtest_id（如果提供）
        if backtest_id is not None and backtest_id <= 0:
            raise BacktestTaskError("Backtest ID must be a positive integer if provided")
        
        # 如果未提供 backtest_id，則設為 0（讓資料庫自動生成）
        if backtest_id is None:
            backtest_id = 0
        
        return BacktestTask(
            backtest_id=backtest_id,
            strategy_id=strategy_id,
            user_capital_pool_id=user_capital_pool_id,
            start_date=start_date,
            end_date=end_date
        )
    
    def update_date_range(self, new_start_date: date, new_end_date: date) -> None:
        """
        更新回測日期範圍
        
        Args:
            new_start_date: 新的開始日期
            new_end_date: 新的結束日期
            
        Raises:
            BacktestTaskError: 如果更新後違反不變條件
        """
        # 驗證日期範圍（不變條件：startDate <= endDate）
        if new_start_date > new_end_date:
            raise BacktestTaskError(
                f"Start date ({new_start_date}) must be less than or equal to end date ({new_end_date})"
            )
        
        self.start_date = new_start_date
        self.end_date = new_end_date
    
    def get_duration_days(self) -> int:
        """
        取得回測期間的天數
        
        Returns:
            回測期間的天數
        """
        return (self.end_date - self.start_date).days + 1
    
    def _validate_invariants(self) -> None:
        """
        驗證不變條件
        
        Raises:
            BacktestTaskError: 如果違反不變條件
        """
        # 驗證策略 ID 不可為空
        if self.strategy_id is None or self.strategy_id <= 0:
            raise BacktestTaskError("Strategy ID must be a positive integer")
        
        # 驗證日期範圍
        if self.start_date > self.end_date:
            raise BacktestTaskError(
                f"Invariant violation: Start date ({self.start_date}) must be less than or equal to end date ({self.end_date})"
            )

