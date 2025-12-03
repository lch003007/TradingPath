"""
user_capital_pool.py - UserCapitalPool 實體
定義使用者共享資金池領域實體和業務邏輯
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class UserCapitalPool:
    """
    UserCapitalPool 領域實體
    
    使用者的共享資金池，用於策略、回測與監督中共用資金
    封裝使用者資金池的業務邏輯和狀態變更
    
    責任：
    - 管理使用者共享資金池的基本資訊
    - 驗證資金池資料的合法性
    - 提供資金池的操作方法（分配、釋放資金等）
    - 追蹤資金池的更新時間
    - 確保資金池的一致性（總資金 = 可用資金 + 已用資金）
    """
    pool_id: str
    user_id: str
    total_capital: float
    available_capital: float
    used_capital: float
    updated_at: datetime
    
    @staticmethod
    def create(
        user_id: str,
        total_capital: float,
        pool_id: Optional[str] = None
    ) -> "UserCapitalPool":
        """
        建立新的使用者資金池實體
        
        Args:
            user_id: 使用者 ID
            total_capital: 總資金
            pool_id: 資金池 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 UserCapitalPool 實體
            
        Raises:
            ValueError: 資金池資料不合法
        """
        # 驗證使用者 ID
        if not user_id or not user_id.strip():
            raise ValueError("User ID cannot be empty")
        
        # 驗證總資金
        if total_capital < 0:
            raise ValueError("Total capital cannot be negative")
        
        # 生成資金池 ID（如果未提供）
        if pool_id is None:
            import uuid
            pool_id = str(uuid.uuid4())
        
        return UserCapitalPool(
            pool_id=pool_id.strip(),
            user_id=user_id.strip(),
            total_capital=total_capital,
            available_capital=total_capital,
            used_capital=0.0,
            updated_at=datetime.utcnow()
        )
    
    def allocate_capital(self, amount: float) -> None:
        """
        分配資金（從可用資金中扣除）
        
        Args:
            amount: 要分配的資金數量
            
        Raises:
            ValueError: 資金數量不合法或可用資金不足
        """
        if amount <= 0:
            raise ValueError("Allocation amount must be positive")
        
        if amount > self.available_capital:
            raise ValueError(f"Insufficient available capital. Available: {self.available_capital}, Requested: {amount}")
        
        self.available_capital -= amount
        self.used_capital += amount
        self.touch()
        
        # 驗證一致性
        self._validate_consistency()
    
    def release_capital(self, amount: float) -> None:
        """
        釋放資金（將已用資金轉回可用資金）
        
        Args:
            amount: 要釋放的資金數量
            
        Raises:
            ValueError: 資金數量不合法或已用資金不足
        """
        if amount <= 0:
            raise ValueError("Release amount must be positive")
        
        if amount > self.used_capital:
            raise ValueError(f"Insufficient used capital. Used: {self.used_capital}, Requested: {amount}")
        
        self.used_capital -= amount
        self.available_capital += amount
        self.touch()
        
        # 驗證一致性
        self._validate_consistency()
    
    def add_capital(self, amount: float) -> None:
        """
        增加總資金（同時增加可用資金）
        
        Args:
            amount: 要增加的資金數量
            
        Raises:
            ValueError: 資金數量不合法
        """
        if amount <= 0:
            raise ValueError("Capital amount must be positive")
        
        self.total_capital += amount
        self.available_capital += amount
        self.touch()
        
        # 驗證一致性
        self._validate_consistency()
    
    def withdraw_capital(self, amount: float) -> None:
        """
        提取資金（從可用資金中扣除，同時減少總資金）
        
        Args:
            amount: 要提取的資金數量
            
        Raises:
            ValueError: 資金數量不合法或可用資金不足
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > self.available_capital:
            raise ValueError(f"Insufficient available capital. Available: {self.available_capital}, Requested: {amount}")
        
        self.total_capital -= amount
        self.available_capital -= amount
        self.touch()
        
        # 驗證一致性
        self._validate_consistency()
    
    def get_utilization_rate(self) -> float:
        """
        取得資金使用率
        
        Returns:
            資金使用率（0.0 到 1.0 之間）
        """
        if self.total_capital == 0:
            return 0.0
        
        return self.used_capital / self.total_capital
    
    def has_available_capital(self, amount: float) -> bool:
        """
        檢查是否有足夠的可用資金
        
        Args:
            amount: 需要的資金數量
            
        Returns:
            是否有足夠的可用資金
        """
        return self.available_capital >= amount
    
    def _validate_consistency(self) -> None:
        """
        驗證資金池的一致性
        
        確保：總資金 = 可用資金 + 已用資金
        
        Raises:
            ValueError: 資金池資料不一致
        """
        expected_total = self.available_capital + self.used_capital
        
        # 允許小的浮點數誤差（0.01）
        if abs(self.total_capital - expected_total) > 0.01:
            raise ValueError(
                f"Capital pool inconsistency detected. "
                f"Total: {self.total_capital}, "
                f"Available: {self.available_capital}, "
                f"Used: {self.used_capital}, "
                f"Expected Total: {expected_total}"
            )
    
    def touch(self) -> None:
        """
        更新時間戳
        
        用於標記資金池已被修改
        """
        self.updated_at = datetime.utcnow()


