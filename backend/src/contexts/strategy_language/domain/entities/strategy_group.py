"""
strategy_group.py - StrategyGroup 實體
定義策略群組領域實體和業務邏輯
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class StrategyGroup:
    """
    StrategyGroup 領域實體
    
    策略分組，用於管理策略分類與條件集合
    封裝策略群組的業務邏輯和狀態變更
    """
    id: int
    name: str
    description: Optional[str] = None
    
    @staticmethod
    def create(
        name: str,
        description: Optional[str] = None,
        group_id: Optional[int] = None
    ) -> "StrategyGroup":
        """
        建立新的策略群組實體
        
        Args:
            name: 群組名稱
            description: 群組描述（可選）
            group_id: 群組 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 StrategyGroup 實體
            
        Raises:
            ValueError: 群組資料不合法
        """
        # 驗證群組名稱
        if not name or not name.strip():
            raise ValueError("Strategy group name cannot be empty")
        
        # 驗證 group_id（如果提供）
        if group_id is not None and group_id <= 0:
            raise ValueError("Group id must be a positive integer if provided")
        
        # 如果未提供 group_id，則設為 0（讓資料庫自動生成）
        if group_id is None:
            group_id = 0
        
        return StrategyGroup(
            id=group_id,
            name=name.strip(),
            description=description.strip() if description else None
        )
    
    def update_name(self, new_name: str) -> None:
        """
        更新群組名稱
        
        Args:
            new_name: 新的群組名稱
            
        Raises:
            ValueError: 群組名稱不合法
        """
        if not new_name or not new_name.strip():
            raise ValueError("Strategy group name cannot be empty")
        
        self.name = new_name.strip()
    
    def update_description(self, new_description: Optional[str]) -> None:
        """
        更新群組描述
        
        Args:
            new_description: 新的群組描述（可選）
        """
        self.description = new_description.strip() if new_description else None
    
    def validate(self) -> bool:
        """
        驗證群組完整性
        
        Returns:
            群組是否完整有效
        """
        return self.id is not None and self.id > 0 and bool(self.name)
    
    def __str__(self) -> str:
        """字串表示"""
        return f"StrategyGroup(id={self.id}, name='{self.name}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"StrategyGroup(id={self.id}, name='{self.name}', "
            f"description='{self.description}')"
        )








