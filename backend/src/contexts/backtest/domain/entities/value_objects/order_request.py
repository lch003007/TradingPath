"""
order_request.py - OrderRequest 值物件
定義買賣下單請求值物件
"""

from dataclasses import dataclass

from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction


@dataclass(frozen=True)
class OrderRequest:
    """
    OrderRequest 值物件
    
    買賣下單請求，包含股票代碼、價格、數量和交易方向
    值物件是不可變的，一旦建立就不能修改
    
    責任：
    - 封裝下單請求的資訊
    - 驗證下單請求資料的合法性
    - 確保下單請求的一致性
    
    不變條件（Invariants）：
    - symbol 不可為空
    - price > 0
    - quantity > 0
    
    使用場景：
    - 回測引擎產生交易訊號時
    - 執行交易時建立下單請求
    """
    symbol: str
    price: float
    quantity: float
    side: TradeAction
    
    @staticmethod
    def create(
        symbol: str,
        price: float,
        quantity: float,
        side: TradeAction
    ) -> "OrderRequest":
        """
        建立新的 OrderRequest 值物件
        
        Args:
            symbol: 股票代碼
            price: 交易價格（必須大於 0）
            quantity: 交易數量（必須大於 0）
            side: 交易方向（TradeAction 值物件）
            
        Returns:
            新的 OrderRequest 值物件
            
        Raises:
            ValueError: 下單請求資料不合法
        """
        # 驗證股票代碼
        if not symbol or not symbol.strip():
            raise ValueError("Symbol cannot be empty")
        
        # 驗證價格（不變條件：price > 0）
        if price <= 0:
            raise ValueError(f"Price must be greater than 0, got {price}")
        
        # 驗證數量（不變條件：quantity > 0）
        if quantity <= 0:
            raise ValueError(f"Quantity must be greater than 0, got {quantity}")
        
        return OrderRequest(
            symbol=symbol.strip().upper(),
            price=price,
            quantity=quantity,
            side=side
        )
    
    def get_total_value(self) -> float:
        """
        計算交易總金額
        
        Returns:
            交易總金額（price * quantity）
        """
        return self.price * self.quantity
    
    def __str__(self) -> str:
        """返回下單請求的字串表示"""
        return f"OrderRequest({self.side} {self.quantity} {self.symbol} @ {self.price})"

