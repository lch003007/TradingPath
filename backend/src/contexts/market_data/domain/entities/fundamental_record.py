"""
fundamental_record.py - FundamentalRecord 實體
定義基本面紀錄資料領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class FundamentalRecord:
    """
    FundamentalRecord 領域實體
    
    基本面紀錄資料
    封裝基本面資料的業務邏輯和驗證
    """
    id: int
    symbol: str
    date: date
    eps: Optional[float] = None  # 每股盈餘 (Earnings Per Share)
    roe: Optional[float] = None  # 股東權益報酬率 (Return on Equity)
    revenue: Optional[float] = None  # 營收
    
    @staticmethod
    def create(
        symbol: str,
        date: date,
        eps: Optional[float] = None,
        roe: Optional[float] = None,
        revenue: Optional[float] = None
    ) -> "FundamentalRecord":
        """
        建立新的基本面紀錄資料實體
        
        Args:
            symbol: 股票代碼
            date: 日期
            eps: 每股盈餘
            roe: 股東權益報酬率（百分比，例如 15.5 表示 15.5%）
            revenue: 營收
            
        Returns:
            新的 FundamentalRecord 實體
            
        Raises:
            ValueError: 基本面資料不合法
        """
        # 驗證 ROE 範圍（通常為 -100% 到 100% 之間，但允許更大範圍）
        if roe is not None and (roe < -1000 or roe > 1000):
            raise ValueError("ROE should be between -1000% and 1000%")
        
        # 驗證營收不能為負
        if revenue is not None and revenue < 0:
            raise ValueError("Revenue cannot be negative")
        
        return FundamentalRecord(
            id=0,  # 新實體，ID 由資料庫生成
            symbol=symbol.upper().strip(),
            date=date,
            eps=eps,
            roe=roe,
            revenue=revenue
        )
    
    def has_complete_data(self) -> bool:
        """
        檢查是否包含完整的基本面資料
        
        Returns:
            是否包含所有基本面資料
        """
        return (
            self.eps is not None and
            self.roe is not None and
            self.revenue is not None
        )
    
    def get_roe_percent(self) -> Optional[float]:
        """
        取得 ROE 百分比值（已為百分比格式）
        
        Returns:
            ROE 百分比值，如果不存在則回傳 None
        """
        return self.roe
    
    def is_profitable(self) -> Optional[bool]:
        """
        檢查是否獲利（EPS > 0）
        
        Returns:
            是否獲利，如果 EPS 不存在則回傳 None
        """
        if self.eps is None:
            return None
        return self.eps > 0
    
    def has_positive_roe(self) -> Optional[bool]:
        """
        檢查 ROE 是否為正
        
        Returns:
            ROE 是否為正，如果 ROE 不存在則回傳 None
        """
        if self.roe is None:
            return None
        return self.roe > 0
    
    def __str__(self) -> str:
        """字串表示"""
        return f"FundamentalRecord(symbol='{self.symbol}', date={self.date}, eps={self.eps}, roe={self.roe})"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"FundamentalRecord(id={self.id}, symbol='{self.symbol}', date={self.date}, "
            f"eps={self.eps}, roe={self.roe}, revenue={self.revenue})"
        )




