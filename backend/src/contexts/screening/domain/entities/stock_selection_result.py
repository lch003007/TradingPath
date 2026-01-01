"""
stock_selection_result.py - StockSelectionResult 實體
定義選股結果領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import uuid

from .value_objects.selection_type import SelectionType


@dataclass
class StockSelectionResult:
    """
    StockSelectionResult 領域實體
    
    一次選股結果，封裝選股結果的業務邏輯和狀態變更
    
    責任：
    - 管理選股結果的基本資訊
    - 驗證選股結果的合法性（symbols 必須非空）
    - 提供選股結果的操作方法（查詢、驗證等）
    - 追蹤選股結果的生成時間
    
    不變條件：
    - symbols 必須非空（至少包含一個股票代碼）
    - selection_id 必須唯一
    - generated_at 必須是有效的時間戳
    """
    selection_id: int
    user_id: int
    type: SelectionType
    symbols: List[str]
    generated_at: datetime
    
    @staticmethod
    def create(
        user_id: int,
        type: SelectionType,
        symbols: List[str],
        selection_id: Optional[int] = None,
        generated_at: Optional[datetime] = None
    ) -> "StockSelectionResult":
        """
        建立新的選股結果實體
        
        Args:
            user_id: 使用者 ID（整數）
            type: 選股結果類型（SelectionType 值物件）
            symbols: 股票代碼列表（必須非空）
            selection_id: 選股結果 ID（可選，如果不提供則由資料庫自動生成，設為0）
            generated_at: 生成時間（可選，如果不提供則使用當前時間）
            
        Returns:
            新的 StockSelectionResult 實體
            
        Raises:
            ValueError: 選股結果資料不合法
        """
        # 驗證使用者 ID
        if user_id is None or user_id <= 0:
            raise ValueError("User ID must be a positive integer")
        
        # 驗證選股結果類型
        if type is None:
            raise ValueError("Selection type cannot be None")
        
        # 驗證股票代碼列表（必須非空）
        if symbols is None:
            raise ValueError("Symbols cannot be None")
        
        if not isinstance(symbols, list):
            raise ValueError("Symbols must be a list")
        
        if len(symbols) == 0:
            raise ValueError("Symbols cannot be empty (selection result must contain at least one symbol)")
        
        # 過濾空字串和重複的股票代碼
        symbols = [s.strip().upper() for s in symbols if s and s.strip()]
        symbols = list(dict.fromkeys(symbols))  # 移除重複，保持順序
        
        # 再次驗證過濾後不為空
        if len(symbols) == 0:
            raise ValueError("Symbols cannot be empty after filtering (selection result must contain at least one valid symbol)")
        
        # 如果未提供 selection_id，設為 0（讓資料庫自動生成）
        if selection_id is None:
            selection_id = 0
        elif selection_id < 0:
            raise ValueError("Selection ID must be a non-negative integer")
        
        # 使用當前時間（如果未提供）
        if generated_at is None:
            generated_at = datetime.utcnow()
        
        return StockSelectionResult(
            selection_id=selection_id,
            user_id=user_id,
            type=type,
            symbols=symbols,
            generated_at=generated_at
        )
    
    def get_symbol_count(self) -> int:
        """
        取得選股結果中的股票數量
        
        Returns:
            股票數量
        """
        return len(self.symbols)
    
    def contains_symbol(self, symbol: str) -> bool:
        """
        檢查選股結果是否包含指定的股票代碼
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否包含該股票代碼
        """
        if not symbol or not symbol.strip():
            return False
        
        symbol = symbol.strip().upper()
        return symbol in self.symbols
    
    def get_symbols(self) -> List[str]:
        """
        取得股票代碼列表（副本）
        
        Returns:
            股票代碼列表的副本
        """
        return list(self.symbols)
    
    def is_empty(self) -> bool:
        """
        檢查選股結果是否為空
        
        Returns:
            是否為空（根據不變條件，這應該永遠返回 False）
        """
        return len(self.symbols) == 0
    
    def validate_invariant(self) -> bool:
        """
        驗證不變條件
        
        Returns:
            是否符合不變條件
            
        Raises:
            ValueError: 違反不變條件
        """
        if len(self.symbols) == 0:
            raise ValueError("Selection result invariant violation: symbols must not be empty")
        
        if not self.selection_id or not self.selection_id.strip():
            raise ValueError("Selection result invariant violation: selection_id must not be empty")
        
        if self.user_id is None or self.user_id <= 0:
            raise ValueError("Selection result invariant violation: user_id must be a positive integer")
        
        if self.type is None:
            raise ValueError("Selection result invariant violation: type must not be None")
        
        return True


