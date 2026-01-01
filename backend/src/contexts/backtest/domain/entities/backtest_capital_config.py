"""
backtest_capital_config.py - BacktestCapitalConfig 實體
定義回測資金設定領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from decimal import Decimal


@dataclass
class BacktestCapitalConfig:
    """
    BacktestCapitalConfig 領域實體
    
    回測用初始資金設定，使用者可自行命名
    純設定值，不是狀態
    
    責任：
    - 管理回測資金設定的基本資訊
    - 驗證資金設定資料的合法性
    """
    id: int
    user_id: int
    name: str
    initial_capital: Decimal
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    
    @staticmethod
    def create(
        user_id: int,
        name: str,
        initial_capital: Decimal,
        config_id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        deleted_at: Optional[datetime] = None
    ) -> "BacktestCapitalConfig":
        """
        建立新的回測資金設定實體
        
        Args:
            user_id: 使用者 ID（必填，整數）
            name: 使用者自訂名稱（必填，例如：保守 10 萬、激進 100 萬）
            initial_capital: 初始資金（必填，必須大於 0）
            config_id: 設定 ID（可選，如果不提供則由資料庫自動生成）
            created_at: 建立時間（可選，如果不提供則使用當前時間）
            updated_at: 更新時間（可選，如果不提供則使用當前時間）
            deleted_at: 刪除時間（可選，軟刪除用）
            
        Returns:
            新的 BacktestCapitalConfig 實體
            
        Raises:
            ValueError: 資金設定資料不合法
        """
        # 驗證使用者 ID
        if user_id is None or user_id <= 0:
            raise ValueError("User ID must be a positive integer")
        
        # 驗證名稱
        if not name or not name.strip():
            raise ValueError("Name cannot be empty")
        
        # 驗證初始資金
        if initial_capital is None or initial_capital <= 0:
            raise ValueError("Initial capital must be greater than 0")
        
        # 驗證 config_id（如果提供）
        if config_id is not None and config_id <= 0:
            raise ValueError("Config ID must be a positive integer if provided")
        
        # 如果未提供 config_id，則設為 0（讓資料庫自動生成）
        if config_id is None:
            config_id = 0
        
        # 如果未提供時間戳記，則使用當前時間
        if created_at is None:
            created_at = datetime.utcnow()
        if updated_at is None:
            updated_at = datetime.utcnow()
        
        return BacktestCapitalConfig(
            id=config_id,
            user_id=user_id,
            name=name.strip(),
            initial_capital=initial_capital,
            created_at=created_at,
            updated_at=updated_at,
            deleted_at=deleted_at
        )
    
    def update_name(self, new_name: str) -> None:
        """
        更新設定名稱
        
        Args:
            new_name: 新的設定名稱
            
        Raises:
            ValueError: 名稱不合法
        """
        if not new_name or not new_name.strip():
            raise ValueError("Name cannot be empty")
        
        self.name = new_name.strip()
        self.updated_at = datetime.utcnow()
    
    def update_initial_capital(self, new_capital: Decimal) -> None:
        """
        更新初始資金
        
        Args:
            new_capital: 新的初始資金
            
        Raises:
            ValueError: 資金不合法
        """
        if new_capital is None or new_capital <= 0:
            raise ValueError("Initial capital must be greater than 0")
        
        self.initial_capital = new_capital
        self.updated_at = datetime.utcnow()
    
    def soft_delete(self) -> None:
        """
        軟刪除設定
        """
        self.deleted_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def is_deleted(self) -> bool:
        """
        檢查是否已軟刪除
        
        Returns:
            是否已軟刪除
        """
        return self.deleted_at is not None

