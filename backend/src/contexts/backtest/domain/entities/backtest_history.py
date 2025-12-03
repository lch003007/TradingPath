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
    backtest_record_id: str
    user_id: str
    strategy_id: str
    backtest_id: str
    summary: Dict[str, Any]
    executed_at: datetime
    
    @staticmethod
    def create(
        user_id: str,
        strategy_id: str,
        backtest_id: str,
        summary: Dict[str, Any],
        executed_at: Optional[datetime] = None,
        backtest_record_id: Optional[str] = None
    ) -> "BacktestHistory":
        """
        建立新的回測歷史紀錄實體
        
        Args:
            user_id: 使用者 ID
            strategy_id: 策略 ID
            backtest_id: 回測任務 ID
            summary: 回測摘要（字典格式）
            executed_at: 執行時間（可選，如果不提供則使用當前時間）
            backtest_record_id: 回測紀錄 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 BacktestHistory 實體
            
        Raises:
            BacktestHistoryError: 回測歷史紀錄資料不合法
        """
        # 驗證使用者 ID
        if not user_id or not user_id.strip():
            raise BacktestHistoryError("User ID cannot be empty")
        
        # 驗證策略 ID
        if not strategy_id or not strategy_id.strip():
            raise BacktestHistoryError("Strategy ID cannot be empty")
        
        # 驗證回測任務 ID
        if not backtest_id or not backtest_id.strip():
            raise BacktestHistoryError("Backtest ID cannot be empty")
        
        # 驗證摘要
        if summary is None:
            raise BacktestHistoryError("Summary cannot be None")
        
        # 使用當前時間（如果不提供）
        if executed_at is None:
            executed_at = datetime.utcnow()
        
        # 生成 ID（如果未提供）
        if backtest_record_id is None:
            import uuid
            backtest_record_id = f"backtest-record-{uuid.uuid4().hex[:8]}"
        
        return BacktestHistory(
            backtest_record_id=backtest_record_id,
            user_id=user_id.strip(),
            strategy_id=strategy_id.strip(),
            backtest_id=backtest_id.strip(),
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

