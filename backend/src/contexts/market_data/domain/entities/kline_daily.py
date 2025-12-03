"""
kline_daily.py - KlineDaily 實體
定義每日 K 線資料領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class KlineDaily:
    """
    KlineDaily 領域實體
    
    每日 K 線資料（日線）
    封裝 K 線資料的業務邏輯和驗證
    """
    id: int
    symbol: str
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    
    @staticmethod
    def create(
        symbol: str,
        date: date,
        open: float,
        high: float,
        low: float,
        close: float,
        volume: float
    ) -> "KlineDaily":
        """
        建立新的每日 K 線資料實體
        
        Args:
            symbol: 股票代碼
            date: 日期
            open: 開盤價
            high: 最高價
            low: 最低價
            close: 收盤價
            volume: 成交量
            
        Returns:
            新的 KlineDaily 實體
            
        Raises:
            ValueError: 價格或成交量資料不合法
        """
        # 驗證價格邏輯
        if high < low:
            raise ValueError("High price cannot be less than low price")
        if open < low or open > high:
            raise ValueError("Open price must be between low and high")
        if close < low or close > high:
            raise ValueError("Close price must be between low and high")
        if volume < 0:
            raise ValueError("Volume cannot be negative")
        if any(price < 0 for price in [open, high, low, close]):
            raise ValueError("Prices cannot be negative")
        
        return KlineDaily(
            id=0,  # 新實體，ID 由資料庫生成
            symbol=symbol.upper().strip(),
            date=date,
            open=open,
            high=high,
            low=low,
            close=close,
            volume=volume
        )
    
    def validate_price_range(self) -> bool:
        """
        驗證價格範圍是否合理
        
        Returns:
            價格範圍是否合理
        """
        return (
            self.low <= self.open <= self.high and
            self.low <= self.close <= self.high and
            self.high >= self.low
        )
    
    def get_price_change(self) -> float:
        """
        計算價格變動（收盤價 - 開盤價）
        
        Returns:
            價格變動金額
        """
        return self.close - self.open
    
    def get_price_change_percent(self) -> float:
        """
        計算價格變動百分比
        
        Returns:
            價格變動百分比
        """
        if self.open == 0:
            return 0.0
        return ((self.close - self.open) / self.open) * 100
    
    def get_amplitude(self) -> float:
        """
        計算振幅（最高價 - 最低價）
        
        Returns:
            振幅金額
        """
        return self.high - self.low
    
    def get_amplitude_percent(self) -> float:
        """
        計算振幅百分比
        
        Returns:
            振幅百分比
        """
        if self.low == 0:
            return 0.0
        return ((self.high - self.low) / self.low) * 100
    
    def is_positive(self) -> bool:
        """
        檢查是否為上漲（收盤價 > 開盤價）
        
        Returns:
            是否上漲
        """
        return self.close > self.open
    
    def is_negative(self) -> bool:
        """
        檢查是否為下跌（收盤價 < 開盤價）
        
        Returns:
            是否下跌
        """
        return self.close < self.open
    
    def __str__(self) -> str:
        """字串表示"""
        return f"KlineDaily(symbol='{self.symbol}', date={self.date}, close={self.close})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"KlineDaily(id={self.id}, symbol='{self.symbol}', date={self.date}, "
            f"open={self.open}, high={self.high}, low={self.low}, close={self.close}, volume={self.volume})"
        )




