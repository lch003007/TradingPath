"""
backtest_results.py - BacktestResults ORM 模型
定義回測結果資料表結構
"""

from sqlalchemy import Column, String, Integer, Float
from src.core.db.connection import Base


class BacktestResults(Base):
    """
    回測結果模型
    
    對應資料表：backtest_results
    主鍵：backtest_id (auto increment)
    """
    __tablename__ = "backtest_results"
    
    # 主鍵
    backtest_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 回測結果指標
    win_rate = Column(Float, nullable=False)
    max_drawdown = Column(Float, nullable=False)
    total_return = Column(Float, nullable=False)
    annualized_return = Column(Float, nullable=True)
    max_single_gain = Column(Float, nullable=True)
    max_single_loss = Column(Float, nullable=True)
    
    def __repr__(self):
        return (
            f"<BacktestResults(backtest_id={self.backtest_id}, win_rate={self.win_rate}, "
            f"total_return={self.total_return}, annualized_return={self.annualized_return})>"
        )

