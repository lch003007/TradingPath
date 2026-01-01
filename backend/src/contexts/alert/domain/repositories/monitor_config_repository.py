"""
monitor_config_repository.py - MonitorConfig Repository 介面
定義監督設定儲存庫的抽象介面
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from src.contexts.alert.domain.entities.monitor_config import MonitorConfig


class MonitorConfigRepository(ABC):
    """
    MonitorConfig Repository 介面
    
    定義監督設定儲存庫的操作方法
    實作應在 Infrastructure 層提供
    
    責任：
    - 提供監督設定的持久化操作
    - 提供監督設定的查詢方法
    - 確保資料存取的一致性
    """
    
    @abstractmethod
    def save(self, monitor_config: MonitorConfig) -> MonitorConfig:
        """
        儲存監督設定
        
        Args:
            monitor_config: 監督設定實體
            
        Returns:
            儲存後的監督設定實體
        """
        pass
    
    @abstractmethod
    def find_by_id(self, monitor_config_id: int) -> Optional[MonitorConfig]:
        """
        根據 ID 查詢監督設定
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            監督設定實體，如果不存在則返回 None
        """
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: int) -> List[MonitorConfig]:
        """
        根據使用者 ID 查詢監督設定列表
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            監督設定實體列表
        """
        pass
    
    @abstractmethod
    def find_by_strategy_id(self, strategy_id: int) -> List[MonitorConfig]:
        """
        根據策略 ID 查詢監督設定列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            監督設定實體列表
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[MonitorConfig]:
        """
        查詢所有監督設定
        
        Returns:
            所有監督設定實體列表
        """
        pass
    
    @abstractmethod
    def delete(self, monitor_config_id: int) -> bool:
        """
        刪除監督設定
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        pass


