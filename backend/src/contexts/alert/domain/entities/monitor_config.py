"""
monitor_config.py - MonitorConfig 實體
定義監督設定領域實體和業務邏輯
"""

from dataclasses import dataclass
from typing import Optional, List

from src.contexts.alert.domain.entities.value_objects.execution_frequency import ExecutionFrequency
from src.contexts.alert.domain.errors.alert_errors import MonitorConfigError


@dataclass
class MonitorConfig:
    """
    MonitorConfig 領域實體
    
    監督設定，支持 symbols 與股票池來源，其中股票池來源會 snapshot，
    以避免動態變動造成監督行為不一致。
    封裝監督設定的業務邏輯和狀態變更
    
    責任：
    - 管理監督設定的基本資訊
    - 驗證監督設定資料的合法性
    - 確保監督設定的不變條件（invariants）
    - 提供監督設定的操作方法
    - 管理 symbols 與股票池來源的選擇邏輯
    
    不變條件（Invariants）：
    - strategyId 不可為空
    - symbols 與 stockPoolId 至少其一存在
    
    使用場景：
    - 使用者建立監督設定時
    - 監督服務讀取監督設定時
    - 監督任務根據設定執行監督時
    """
    monitor_config_id: str
    user_id: str
    strategy_id: str
    symbols: List[str]
    stock_pool_id: Optional[str]
    snapshot_stock_pool_symbols: List[str]
    execution_frequency: ExecutionFrequency
    
    @staticmethod
    def create(
        user_id: str,
        strategy_id: str,
        execution_frequency: ExecutionFrequency,
        symbols: Optional[List[str]] = None,
        stock_pool_id: Optional[str] = None,
        monitor_config_id: Optional[str] = None
    ) -> "MonitorConfig":
        """
        建立新的監督設定實體
        
        Args:
            user_id: 使用者 ID
            strategy_id: 策略 ID（必填）
            execution_frequency: 執行頻率（ExecutionFrequency 值物件）
            symbols: 股票代碼列表（可選）
            stock_pool_id: 股票池 ID（可選）
            monitor_config_id: 監督設定 ID（可選，如果不提供則由系統生成）
            
        Returns:
            新的 MonitorConfig 實體
            
        Raises:
            MonitorConfigError: 監督設定資料不合法
        """
        # 驗證使用者 ID
        if not user_id or not user_id.strip():
            raise MonitorConfigError("User ID cannot be empty")
        
        # 驗證策略 ID（不變條件：strategyId 不可為空）
        if not strategy_id or not strategy_id.strip():
            raise MonitorConfigError("Strategy ID cannot be empty")
        
        # 驗證 symbols 與 stockPoolId 至少其一存在（不變條件）
        symbols_list = symbols or []
        stock_pool_id_str = stock_pool_id.strip() if stock_pool_id and stock_pool_id.strip() else None
        
        if not symbols_list and not stock_pool_id_str:
            raise MonitorConfigError(
                "Either symbols or stock_pool_id must be provided. "
                "At least one of them is required."
            )
        
        # 驗證 symbols 列表中的每個股票代碼
        validated_symbols = []
        for symbol in symbols_list:
            if symbol and symbol.strip():
                validated_symbols.append(symbol.strip().upper())
        
        # 如果使用股票池，snapshot_stock_pool_symbols 初始為空列表
        # 實際的 snapshot 會在建立後由外部服務填充
        snapshot_symbols = []
        
        # 生成 ID（如果未提供）
        if monitor_config_id is None:
            import uuid
            monitor_config_id = f"monitor-config-{uuid.uuid4().hex[:8]}"
        
        return MonitorConfig(
            monitor_config_id=monitor_config_id,
            user_id=user_id.strip(),
            strategy_id=strategy_id.strip(),
            symbols=validated_symbols,
            stock_pool_id=stock_pool_id_str,
            snapshot_stock_pool_symbols=snapshot_symbols,
            execution_frequency=execution_frequency
        )
    
    def update_symbols(self, new_symbols: List[str]) -> None:
        """
        更新股票代碼列表
        
        Args:
            new_symbols: 新的股票代碼列表
            
        Raises:
            MonitorConfigError: 如果更新後違反不變條件
        """
        validated_symbols = []
        for symbol in new_symbols:
            if symbol and symbol.strip():
                validated_symbols.append(symbol.strip().upper())
        
        # 驗證不變條件：symbols 與 stockPoolId 至少其一存在
        if not validated_symbols and not self.stock_pool_id:
            raise MonitorConfigError(
                "Cannot update symbols: Either symbols or stock_pool_id must exist. "
                "Cannot remove all symbols when stock_pool_id is not set."
            )
        
        self.symbols = validated_symbols
    
    def update_stock_pool_id(self, new_stock_pool_id: Optional[str]) -> None:
        """
        更新股票池 ID
        
        Args:
            new_stock_pool_id: 新的股票池 ID（可選）
            
        Raises:
            MonitorConfigError: 如果更新後違反不變條件
        """
        stock_pool_id_str = new_stock_pool_id.strip() if new_stock_pool_id and new_stock_pool_id.strip() else None
        
        # 驗證不變條件：symbols 與 stockPoolId 至少其一存在
        if not self.symbols and not stock_pool_id_str:
            raise MonitorConfigError(
                "Cannot update stock_pool_id: Either symbols or stock_pool_id must exist. "
                "Cannot remove stock_pool_id when symbols list is empty."
            )
        
        self.stock_pool_id = stock_pool_id_str
        # 當股票池 ID 變更時，清空 snapshot
        if stock_pool_id_str:
            self.snapshot_stock_pool_symbols = []
    
    def update_execution_frequency(self, new_frequency: ExecutionFrequency) -> None:
        """
        更新執行頻率
        
        Args:
            new_frequency: 新的執行頻率（ExecutionFrequency 值物件）
        """
        self.execution_frequency = new_frequency
    
    def set_snapshot_stock_pool_symbols(self, symbols: List[str]) -> None:
        """
        設定股票池快照的股票代碼列表
        
        此方法用於在建立監督設定後，從股票池服務取得股票代碼快照
        
        Args:
            symbols: 股票池快照的股票代碼列表
        """
        validated_symbols = []
        for symbol in symbols:
            if symbol and symbol.strip():
                validated_symbols.append(symbol.strip().upper())
        
        self.snapshot_stock_pool_symbols = validated_symbols
    
    def get_all_symbols(self) -> List[str]:
        """
        取得所有需要監督的股票代碼
        
        如果使用股票池，返回 snapshot_stock_pool_symbols
        否則返回 symbols
        
        Returns:
            需要監督的股票代碼列表
        """
        if self.stock_pool_id:
            # 使用股票池快照
            return self.snapshot_stock_pool_symbols.copy()
        else:
            # 使用直接指定的 symbols
            return self.symbols.copy()
    
    def uses_stock_pool(self) -> bool:
        """
        判斷是否使用股票池來源
        
        Returns:
            True 如果使用股票池，否則為 False
        """
        return self.stock_pool_id is not None and len(self.stock_pool_id) > 0
    
    def _validate_invariants(self) -> None:
        """
        驗證不變條件
        
        Raises:
            MonitorConfigError: 如果違反不變條件
        """
        # 驗證策略 ID 不可為空
        if not self.strategy_id or not self.strategy_id.strip():
            raise MonitorConfigError("Strategy ID cannot be empty")
        
        # 驗證 symbols 與 stockPoolId 至少其一存在
        has_symbols = len(self.symbols) > 0
        has_stock_pool = self.stock_pool_id is not None and len(self.stock_pool_id) > 0
        
        if not has_symbols and not has_stock_pool:
            raise MonitorConfigError(
                "Invariant violation: Either symbols or stock_pool_id must exist"
            )


