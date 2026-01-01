"""
backtest_capital_config.py - BacktestCapitalConfig ORM 模型
定義回測資金設定資料表結構
"""

from sqlalchemy import Column, Integer, String, Numeric, DateTime
from src.core.db.connection import Base


class BacktestCapitalConfig(Base):
    """
    回測資金設定模型
    
    對應資料表：backtest_capital_config
    主鍵：id (auto increment)
    """
    __tablename__ = "backtest_capital_config"
    
    # 主鍵
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 基本資訊
    user_id = Column(Integer, nullable=False, index=True)
    name = Column(String, nullable=False)
    initial_capital = Column(Numeric(precision=20, scale=2), nullable=False)
    
    # 時間戳記
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<BacktestCapitalConfig(id={self.id}, user_id={self.user_id}, name='{self.name}', initial_capital={self.initial_capital})>"

