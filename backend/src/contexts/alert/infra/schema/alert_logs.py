"""
alert_logs.py - AlertLogs ORM 模型
定義警報日誌資料表結構
"""

from sqlalchemy import Column, String, Integer, DateTime, Float
from src.core.db.connection import Base


class AlertLogs(Base):
    """
    警報日誌模型
    
    對應資料表：alert_logs
    主鍵：alert_id (auto increment)
    """
    __tablename__ = "alert_logs"
    
    # 主鍵
    alert_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 關聯資訊
    monitor_config_id = Column(Integer, nullable=False, index=True)
    strategy_id = Column(Integer, nullable=False, index=True)
    symbol = Column(String, nullable=False, index=True)  # symbol 保持 String，因为这是股票代码
    
    # 訊號類型（BUY 或 SELL）
    signal_type = Column(String, nullable=False)
    
    # 時間戳
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # 價格資訊
    price = Column(Float, nullable=False)
    
    def __repr__(self):
        return f"<AlertLogs(alert_id={self.alert_id}, monitor_config_id={self.monitor_config_id}, symbol='{self.symbol}')>"


