"""
monitor_configs.py - MonitorConfigs ORM 模型
定義監督設定資料表結構
"""

from sqlalchemy import Column, String, Integer, Text
from src.core.db.connection import Base


class MonitorConfigs(Base):
    """
    監督設定模型
    
    對應資料表：monitor_configs
    主鍵：monitor_config_id (auto increment)
    """
    __tablename__ = "monitor_configs"
    
    # 主鍵
    monitor_config_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 基本資訊
    user_id = Column(Integer, nullable=False, index=True)
    strategy_id = Column(Integer, nullable=False, index=True)
    
    # 股票來源（symbols 以 JSON 格式存儲在 TEXT 欄位）
    symbols = Column(Text, nullable=True)
    
    # 股票池來源
    stock_pool_id = Column(Integer, nullable=True)
    
    # 股票池快照（以 JSON 格式存儲在 TEXT 欄位）
    snapshot_stock_pool_symbols = Column(Text, nullable=True)
    
    # 執行頻率（Cron 表達式）
    execution_frequency = Column(String, nullable=False)
    
    def __repr__(self):
        return f"<MonitorConfigs(monitor_config_id={self.monitor_config_id}, user_id={self.user_id}, strategy_id={self.strategy_id})>"


