"""
strategy_monitor_tasks.py - StrategyMonitorTasks ORM 模型
定義策略監督任務資料表結構
"""

from sqlalchemy import Column, String, Integer, DateTime
from src.core.db.connection import Base


class StrategyMonitorTasks(Base):
    """
    策略監督任務模型
    
    對應資料表：strategy_monitor_tasks
    主鍵：task_id (auto increment)
    """
    __tablename__ = "strategy_monitor_tasks"
    
    # 主鍵
    task_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 關聯監督設定
    monitor_config_id = Column(Integer, nullable=False, index=True)
    
    # 最後執行時間
    last_executed_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<StrategyMonitorTasks(task_id={self.task_id}, monitor_config_id={self.monitor_config_id})>"


