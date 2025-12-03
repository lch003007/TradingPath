"""
strategy.py - Strategy 實體
定義策略領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Strategy:
    """
    Strategy 領域實體
    
    完整策略定義，包含策略名稱、群組與邏輯樹根節點
    封裝策略的業務邏輯和狀態變更
    """
    id: str
    name: str
    group_id: str
    root_logic_node_id: str
    updated_at: datetime
    
    @staticmethod
    def create(
        name: str,
        group_id: str,
        root_logic_node_id: str,
        strategy_id: Optional[str] = None
    ) -> "Strategy":
        """
        建立新的策略實體
        
        Args:
            name: 策略名稱
            group_id: 策略群組 ID
            root_logic_node_id: 邏輯樹根節點 ID
            strategy_id: 策略 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 Strategy 實體
            
        Raises:
            ValueError: 策略資料不合法
        """
        # 驗證策略名稱
        if not name or not name.strip():
            raise ValueError("Strategy name cannot be empty")
        
        # 驗證群組 ID
        if not group_id or not group_id.strip():
            raise ValueError("Strategy group id cannot be empty")
        
        # 驗證根節點 ID
        if not root_logic_node_id or not root_logic_node_id.strip():
            raise ValueError("Root logic node id cannot be empty")
        
        # 生成策略 ID（如果未提供）
        if strategy_id is None:
            import uuid
            strategy_id = str(uuid.uuid4())
        
        return Strategy(
            id=strategy_id.strip(),
            name=name.strip(),
            group_id=group_id.strip(),
            root_logic_node_id=root_logic_node_id.strip(),
            updated_at=datetime.utcnow()
        )
    
    def update_name(self, new_name: str) -> None:
        """
        更新策略名稱
        
        Args:
            new_name: 新的策略名稱
            
        Raises:
            ValueError: 策略名稱不合法
        """
        if not new_name or not new_name.strip():
            raise ValueError("Strategy name cannot be empty")
        
        self.name = new_name.strip()
        self.updated_at = datetime.utcnow()
    
    def update_root_logic_node(self, new_root_node_id: str) -> None:
        """
        更新邏輯樹根節點
        
        Args:
            new_root_node_id: 新的根節點 ID
            
        Raises:
            ValueError: 根節點 ID 不合法
        """
        if not new_root_node_id or not new_root_node_id.strip():
            raise ValueError("Root logic node id cannot be empty")
        
        self.root_logic_node_id = new_root_node_id.strip()
        self.updated_at = datetime.utcnow()
    
    def update_group(self, new_group_id: str) -> None:
        """
        更新策略群組
        
        Args:
            new_group_id: 新的群組 ID
            
        Raises:
            ValueError: 群組 ID 不合法
        """
        if not new_group_id or not new_group_id.strip():
            raise ValueError("Strategy group id cannot be empty")
        
        self.group_id = new_group_id.strip()
        self.updated_at = datetime.utcnow()
    
    def touch(self) -> None:
        """
        更新策略的更新時間戳記
        """
        self.updated_at = datetime.utcnow()
    
    def validate(self) -> bool:
        """
        驗證策略完整性
        
        Returns:
            策略是否完整有效
        """
        return (
            bool(self.id) and
            bool(self.name) and
            bool(self.group_id) and
            bool(self.root_logic_node_id) and
            self.updated_at is not None
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return f"Strategy(id='{self.id}', name='{self.name}', group_id='{self.group_id}')"
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"Strategy(id='{self.id}', name='{self.name}', group_id='{self.group_id}', "
            f"root_logic_node_id='{self.root_logic_node_id}', updated_at={self.updated_at})"
        )








