"""
stock_update_history.py - StockUpdateHistory 實體
定義股票更新歷史領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class StockUpdateHistory:
    """
    StockUpdateHistory 領域實體
    
    記錄股票的最後更新時間
    封裝股票更新歷史的業務邏輯
    """
    symbol: str
    updated_at: datetime
    
    @staticmethod
    def create(
        symbol: str,
        updated_at: datetime = None
    ) -> "StockUpdateHistory":
        """
        建立新的股票更新歷史實體
        
        Args:
            symbol: 股票代碼
            updated_at: 更新時間（如果為 None 則使用當前時間）
            
        Returns:
            新的 StockUpdateHistory 實體
        """
        if updated_at is None:
            updated_at = datetime.now()
        
        return StockUpdateHistory(
            symbol=symbol.upper().strip(),
            updated_at=updated_at
        )
    
    def update_timestamp(self, updated_at: datetime = None) -> None:
        """
        更新時間戳記
        
        Args:
            updated_at: 更新時間（如果為 None 則使用當前時間）
        """
        if updated_at is None:
            updated_at = datetime.now()
        self.updated_at = updated_at
    
    def is_updated_today(self) -> bool:
        """
        檢查是否在今天更新過
        
        Returns:
            是否在今天更新過
        """
        from datetime import date
        today = date.today()
        return self.updated_at.date() == today
    
    def __str__(self) -> str:
        """字串表示"""
        return f"StockUpdateHistory(symbol='{self.symbol}', updated_at={self.updated_at})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return f"StockUpdateHistory(symbol='{self.symbol}', updated_at={self.updated_at})"

