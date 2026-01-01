"""
backtest_history.py - BacktestHistory ORM 模型
定義回測歷史紀錄資料表結構
"""

import json
from sqlalchemy import Column, String, Integer, DateTime, Text
from src.core.db.connection import Base


class BacktestHistory(Base):
    """
    回測歷史紀錄模型
    
    對應資料表：backtest_history
    主鍵：backtest_record_id (auto increment)
    """
    __tablename__ = "backtest_history"
    
    # 主鍵
    backtest_record_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 基本資訊
    user_id = Column(Integer, nullable=False, index=True)
    strategy_id = Column(Integer, nullable=False, index=True)
    backtest_id = Column(Integer, nullable=False, index=True)
    
    # 回測摘要（以 JSON 格式存儲）
    summary = Column(Text, nullable=False)
    
    # 執行時間
    executed_at = Column(DateTime, nullable=False, index=True)
    
    def __repr__(self):
        return f"<BacktestHistory(backtest_record_id={self.backtest_record_id}, user_id={self.user_id}, strategy_id={self.strategy_id})>"

