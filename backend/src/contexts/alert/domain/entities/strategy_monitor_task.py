"""
strategy_monitor_task.py - StrategyMonitorTask 實體
定義策略監督的週期執行任務領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class StrategyMonitorTask:
    """
    StrategyMonitorTask 領域實體
    
    策略監督的週期執行任務，完全由 MonitorConfig 衍生。
    封裝監督任務的業務邏輯和狀態變更
    
    責任：
    - 管理監督任務的基本資訊
    - 追蹤任務的最後執行時間
    - 提供任務的操作方法
    - 確保任務與 MonitorConfig 的關聯性
    
    使用場景：
    - 監督服務根據 MonitorConfig 建立監督任務時
    - 監督服務執行監督任務時
    - 監督服務更新任務執行時間時
    """
    task_id: str
    monitor_config_id: str
    last_executed_at: Optional[datetime]
    
    @staticmethod
    def create(
        monitor_config_id: str,
        task_id: Optional[str] = None
    ) -> "StrategyMonitorTask":
        """
        建立新的策略監督任務實體
        
        Args:
            monitor_config_id: 監督設定 ID（必填）
            task_id: 任務 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 StrategyMonitorTask 實體
            
        Raises:
            ValueError: 任務資料不合法
        """
        # 驗證監督設定 ID
        if not monitor_config_id or not monitor_config_id.strip():
            raise ValueError("Monitor config ID cannot be empty")
        
        # 生成 ID（如果未提供）
        if task_id is None:
            import uuid
            task_id = f"task-{uuid.uuid4().hex[:8]}"
        
        return StrategyMonitorTask(
            task_id=task_id,
            monitor_config_id=monitor_config_id.strip(),
            last_executed_at=None
        )
    
    def mark_executed(self, executed_at: Optional[datetime] = None) -> None:
        """
        標記任務已執行
        
        Args:
            executed_at: 執行時間（可選，如果不提供則使用當前時間）
        """
        if executed_at is None:
            executed_at = datetime.utcnow()
        
        self.last_executed_at = executed_at
    
    def is_executed(self) -> bool:
        """
        判斷任務是否已執行過
        
        Returns:
            True 如果任務已執行過，否則為 False
        """
        return self.last_executed_at is not None
    
    def get_time_since_last_execution(self) -> Optional[float]:
        """
        取得距離上次執行的時間（秒）
        
        Returns:
            距離上次執行的時間（秒），如果未執行過則返回 None
        """
        if self.last_executed_at is None:
            return None
        
        delta = datetime.utcnow() - self.last_executed_at
        return delta.total_seconds()


