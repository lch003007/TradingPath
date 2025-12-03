"""
backtest_tasks.py - BacktestTasks ORM 模型
定義回測任務資料表結構
"""

from sqlalchemy import Column, String, Date
from src.core.db.connection import Base


class BacktestTasks(Base):
    """
    回測任務模型
    
    對應資料表：backtest_tasks
    主鍵：backtest_id
    """
    __tablename__ = "backtest_tasks"
    
    # 主鍵
    backtest_id = Column(String, primary_key=True, index=True)
    
    # 基本資訊
    strategy_id = Column(String, nullable=False, index=True)
    user_capital_pool_id = Column(String, nullable=False, index=True)
    
    # 日期範圍
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=False, index=True)
    
    def __repr__(self):
        return f"<BacktestTasks(backtest_id='{self.backtest_id}', strategy_id='{self.strategy_id}', start_date='{self.start_date}', end_date='{self.end_date}')>"

