"""
backtest_history.py - BacktestHistory 實體
定義回測摘要紀錄領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional

from src.contexts.backtest.domain.errors.backtest_errors import BacktestHistoryError


@dataclass
class BacktestHistory:
    """
    BacktestHistory 領域實體
    
    回測摘要紀錄。此為 Backtest BC 的內部定義，實際呈現可由 UserData/Report BC 透過 Adapter 取得。
    封裝回測歷史紀錄的業務邏輯和狀態變更
    
    責任：
    - 管理回測歷史紀錄的基本資訊
    - 驗證回測歷史紀錄資料的合法性
    - 提供回測歷史紀錄的操作方法
    
    使用場景：
    - 儲存回測執行記錄時
    - 查詢回測歷史時
    - 其他 BC 透過 Adapter 取得回測摘要時
    """
    backtest_record_id: int
    user_id: int
    strategy_id: int
    backtest_id: int
    summary: Dict[str, Any]
    executed_at: datetime
    
    @staticmethod
    def create(
        user_id: int,
        strategy_id: int,
        backtest_id: int,
        summary: Dict[str, Any],
        executed_at: Optional[datetime] = None,
        backtest_record_id: Optional[int] = None
    ) -> "BacktestHistory":
        """
        建立新的回測歷史紀錄實體
        
        Args:
            user_id: 使用者 ID（整數）
            strategy_id: 策略 ID（整數）
            backtest_id: 回測任務 ID（整數）
            summary: 回測摘要（字典格式）
            executed_at: 執行時間（可選，如果不提供則使用當前時間）
            backtest_record_id: 回測紀錄 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 BacktestHistory 實體
            
        Raises:
            BacktestHistoryError: 回測歷史紀錄資料不合法
        """
        # 驗證使用者 ID
        if user_id is None or user_id <= 0:
            raise BacktestHistoryError("User ID must be a positive integer")
        
        # 驗證策略 ID
        if strategy_id is None or strategy_id <= 0:
            raise BacktestHistoryError("Strategy ID must be a positive integer")
        
        # 驗證回測任務 ID
        if backtest_id is None or backtest_id <= 0:
            raise BacktestHistoryError("Backtest ID must be a positive integer")
        
        # 驗證摘要
        if summary is None:
            raise BacktestHistoryError("Summary cannot be None")
        
        # 使用當前時間（如果不提供）
        if executed_at is None:
            executed_at = datetime.utcnow()
        
        # 驗證 backtest_record_id（如果提供）
        if backtest_record_id is not None and backtest_record_id <= 0:
            raise BacktestHistoryError("Backtest record ID must be a positive integer if provided")
        
        # 如果未提供 backtest_record_id，則設為 0（讓資料庫自動生成）
        if backtest_record_id is None:
            backtest_record_id = 0
        
        return BacktestHistory(
            backtest_record_id=backtest_record_id,
            user_id=user_id,
            strategy_id=strategy_id,
            backtest_id=backtest_id,
            summary=summary,
            executed_at=executed_at
        )
    
    def update_summary(self, new_summary: Dict[str, Any]) -> None:
        """
        更新回測摘要
        
        Args:
            new_summary: 新的回測摘要（字典格式）
            
        Raises:
            BacktestHistoryError: 如果更新後資料不合法
        """
        if new_summary is None:
            raise BacktestHistoryError("Summary cannot be None")
        
        self.summary = new_summary

