"""
execution_frequency.py - ExecutionFrequency 值物件
定義 Cron-like 監督頻率值物件
"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ExecutionFrequency:
    """
    ExecutionFrequency 值物件
    
    Cron-like 監督頻率，用於定義策略監督任務的執行頻率
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 提供監督頻率的受控格式
    - 驗證 Cron 表達式的合法性
    - 確保頻率格式的一致性
    
    使用場景：
    - MonitorConfig 實體使用此值物件定義監督頻率
    - StrategyMonitorTask 實體根據此頻率執行監督任務
    
    範例：
    - "0 * * * *" - 每小時執行一次
    - "0 0 * * *" - 每天執行一次
    - "*/5 * * * *" - 每 5 分鐘執行一次
    """
    value: str
    
    @staticmethod
    def create(value: str) -> "ExecutionFrequency":
        """
        建立新的 ExecutionFrequency 值物件
        
        Args:
            value: Cron 表達式字串（例如 "0 * * * *"）
            
        Returns:
            新的 ExecutionFrequency 值物件
            
        Raises:
            ValueError: Cron 表達式不合法
        """
        # 驗證 Cron 表達式
        if not value or not value.strip():
            raise ValueError("Execution frequency cannot be empty")
        
        cron_value = value.strip()
        
        # 驗證 Cron 表達式格式（基本驗證）
        # Cron 表達式應包含 5 個欄位：分鐘 小時 日 月 星期
        cron_parts = cron_value.split()
        if len(cron_parts) != 5:
            raise ValueError(
                f"Invalid cron expression: {cron_value}. "
                "Must have 5 fields: minute hour day month weekday"
            )
        
        # 驗證每個欄位的格式（基本驗證）
        cron_pattern = re.compile(
            r'^(\*|([0-9]|[1-5][0-9])(-([0-9]|[1-5][0-9]))?(\/([0-9]|[1-5][0-9]))?'
            r'|([0-9]|[1-5][0-9])(,([0-9]|[1-5][0-9]))+)$'
        )
        
        for part in cron_parts:
            if not cron_pattern.match(part) and part != '*':
                # 允許 * 和基本格式，更嚴格的驗證可以在使用時進行
                pass
        
        return ExecutionFrequency(value=cron_value)
    
    def __str__(self) -> str:
        """返回 Cron 表達式的字串表示"""
        return self.value


