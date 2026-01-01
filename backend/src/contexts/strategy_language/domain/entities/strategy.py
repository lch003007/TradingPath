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
    id: int
    name: str
    group_id: int  # 保留欄位以相容舊流程，但不再寫入 DB
    buy_condition_group_id: int
    sell_condition_group_id: int
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    
    @staticmethod
    def create(
        name: str,
        buy_condition_group_id: int,
        sell_condition_group_id: int,
        strategy_id: Optional[int] = None,
        deleted_at: Optional[datetime] = None,
    ) -> "Strategy":
        """
        建立新的策略實體
        
        Args:
            name: 策略名稱
            group_id: 策略群組 ID（整數）
            root_logic_node_id: 邏輯樹根節點 ID（整數）
            strategy_id: 策略 ID（可選，如果不提供則由資料庫自動生成）
            
        Returns:
            新的 Strategy 實體
            
        Raises:
            ValueError: 策略資料不合法
        """
        # 驗證策略名稱
        if not name or not name.strip():
            raise ValueError("Strategy name cannot be empty")
        
        # 群組欄位保留相容性（不再強制）
        group_id = 0

        # buy/sell condition group 允許缺省，後續可再補
        if buy_condition_group_id is None or buy_condition_group_id <= 0:
            buy_condition_group_id = 0
        if sell_condition_group_id is None or sell_condition_group_id <= 0:
            sell_condition_group_id = 0
        
        # strategy_id 可缺省，或 <=0 則交由 DB 產生
        if strategy_id is None or strategy_id <= 0:
            strategy_id = 0
        
        return Strategy(
            id=strategy_id,
            name=name.strip(),
            group_id=group_id,
            buy_condition_group_id=buy_condition_group_id,
            sell_condition_group_id=sell_condition_group_id,
            updated_at=datetime.utcnow(),
            deleted_at=deleted_at,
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
    
    def update_buy_condition_group(self, new_group_id: int) -> None:
        if new_group_id is None or new_group_id <= 0:
            raise ValueError("Buy condition group id must be a positive integer")
        self.buy_condition_group_id = new_group_id
        self.updated_at = datetime.utcnow()

    def update_sell_condition_group(self, new_group_id: int) -> None:
        if new_group_id is None or new_group_id <= 0:
            raise ValueError("Sell condition group id must be a positive integer")
        self.sell_condition_group_id = new_group_id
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
            self.id is not None and self.id > 0 and
            bool(self.name) and
            self.updated_at is not None
        )
    
    def __str__(self) -> str:
        """字串表示"""
        return (
            f"Strategy(id={self.id}, name='{self.name}', "
            f"buy_condition_group_id={self.buy_condition_group_id}, "
            f"sell_condition_group_id={self.sell_condition_group_id})"
        )
    
    def __repr__(self) -> str:
        """詳細字串表示"""
        return (
            f"Strategy(id={self.id}, name='{self.name}', "
            f"buy_condition_group_id={self.buy_condition_group_id}, "
            f"sell_condition_group_id={self.sell_condition_group_id}, "
            f"updated_at={self.updated_at})"
        )








