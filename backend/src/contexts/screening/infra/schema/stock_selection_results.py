"""
stock_selection_results.py - StockSelectionResults ORM 模型
定義選股結果資料表結構
"""

from sqlalchemy import Column, String, Text, DateTime
from src.core.db.connection import Base


class StockSelectionResults(Base):
    """
    選股結果模型
    
    對應資料表：stock_selection_results
    主鍵：selection_id
    """
    __tablename__ = "stock_selection_results"
    
    # 主鍵
    selection_id = Column(String, primary_key=True, index=True)
    
    # 基本資訊
    user_id = Column(String, nullable=False, index=True)
    type = Column(String, nullable=False)  # 選股類型：QUICK, STRATEGY, SMART, AI
    symbols = Column(Text, nullable=False)  # JSON 格式的股票代碼列表
    generated_at = Column(DateTime, nullable=False, index=True)
    
    def __repr__(self):
        return f"<StockSelectionResults(selection_id='{self.selection_id}', user_id='{self.user_id}', type='{self.type}')>"


