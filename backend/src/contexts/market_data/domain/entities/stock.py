"""
stock.py - Stock 實體
定義股票領域實體和業務邏輯
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Stock:
    """
    Stock 領域實體
    
    代表單一股票的靜態基本資訊
    封裝股票的業務邏輯和狀態變更
    """
    id: int
    symbol: str
    name: str
    listed_date: date
    exchange: str
    is_active: bool = field(default=True)
    
    @staticmethod
    def create(
        symbol: str,
        name: str,
        listed_date: date,
        exchange: str,
        is_active: bool = True
    ) -> "Stock":
        """
        建立新的股票實體
        
        Args:
            symbol: 股票代碼
            name: 股票名稱
            listed_date: 上市日期
            exchange: 交易所
            is_active: 是否啟用
            
        Returns:
            新的 Stock 實體
        """
        return Stock(
            id=0,  # 新實體，ID 由資料庫生成
            symbol=symbol.upper().strip(),
            name=name.strip(),
            listed_date=listed_date,
            exchange=exchange.upper().strip(),
            is_active=is_active
        )
    
    def validate_symbol(self) -> bool:
        """
        驗證股票代碼格式
        
        Returns:
            是否為有效的股票代碼格式
        """
        if not self.symbol or len(self.symbol) == 0:
            return False
        # 基本驗證：股票代碼應為大寫字母和數字組成
        return self.symbol.isalnum() and self.symbol.isupper()
    
    def activate(self) -> None:
        """啟用股票"""
        self.is_active = True
    
    def deactivate(self) -> None:
        """停用股票"""
        self.is_active = False
    
    def is_listed(self) -> bool:
        """
        檢查股票是否已上市
        
        Returns:
            是否已上市（上市日期不為空且已過期）
        """
        from datetime import date
        return self.listed_date is not None and self.listed_date <= date.today()
    
    def __str__(self) -> str:
        """字串表示"""
        return f"Stock(id={self.id}, symbol='{self.symbol}', name='{self.name}', exchange='{self.exchange}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"Stock(id={self.id}, symbol='{self.symbol}', name='{self.name}', "
            f"listed_date={self.listed_date}, exchange='{self.exchange}', is_active={self.is_active})"
        )




