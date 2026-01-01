"""
user_stock_pools.py - Screening context 使用共享的 UserStockPools 模型
這裡僅匯入並重用 stock_pool context 的定義，避免重複宣告同一張表
"""

from src.contexts.stock_pool.infra.schema.user_stock_pools import (
    UserStockPools as StockPoolUserStockPools,
)

# 提供同名匯出，讓現有引用不需修改路徑
UserStockPools = StockPoolUserStockPools