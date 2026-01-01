"""
backtest_capital_config_repository.py - BacktestCapitalConfig Repository 介面
定義回測資金設定儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.backtest.domain.entities.backtest_capital_config import BacktestCapitalConfig


class BacktestCapitalConfigRepository(ABC):
    """
    BacktestCapitalConfig Repository 介面
    
    定義回測資金設定儲存庫的操作方法
    實作應在 Infrastructure 層提供
    """
    
    @abstractmethod
    def save(self, config: BacktestCapitalConfig) -> BacktestCapitalConfig:
        """
        儲存回測資金設定
        
        Args:
            config: 回測資金設定實體
            
        Returns:
            儲存後的回測資金設定實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, config_id: int, include_deleted: bool = False) -> Optional[BacktestCapitalConfig]:
        """
        根據 ID 查詢回測資金設定
        
        Args:
            config_id: 設定 ID（整數）
            include_deleted: 是否包含已刪除的設定（預設為 False）
            
        Returns:
            回測資金設定實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: int, include_deleted: bool = False) -> List[BacktestCapitalConfig]:
        """
        根據使用者 ID 查詢所有回測資金設定
        
        Args:
            user_id: 使用者 ID（整數）
            include_deleted: 是否包含已刪除的設定（預設為 False）
            
        Returns:
            回測資金設定實體列表
        """
        pass
    
    @abstractmethod
    def soft_delete(self, config_id: int) -> bool:
        """
        軟刪除回測資金設定（設定 deleted_at）
        
        Args:
            config_id: 設定 ID（整數）
            
        Returns:
            是否刪除成功
        """
        pass

