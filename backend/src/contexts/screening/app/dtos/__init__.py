"""
Screening Application DTOs
選股應用層資料傳輸物件
"""

from .execute_quick_selection_dto import (
    ExecuteQuickSelectionInputDTO,
    ExecuteQuickSelectionOutputDTO,
)
from .execute_strategy_stock_selection_dto import (
    ExecuteStrategyStockSelectionInputDTO,
    ExecuteStrategyStockSelectionOutputDTO,
)
from .apply_user_stock_pool_dto import (
    ApplyUserStockPoolInputDTO,
    ApplyUserStockPoolOutputDTO,
)
from .generate_selection_result_dto import (
    GenerateSelectionResultInputDTO,
    GenerateSelectionResultOutputDTO,
)
from .save_user_selection_record_dto import (
    SaveUserSelectionRecordInputDTO,
    SaveUserSelectionRecordOutputDTO,
)
from .get_user_selection_record_dto import (
    GetUserSelectionRecordInputDTO,
    GetUserSelectionRecordOutputDTO,
)
from .get_user_selection_history_dto import (
    GetUserSelectionHistoryInputDTO,
    GetUserSelectionHistoryOutputDTO,
)

__all__ = [
    # ExecuteQuickSelection
    "ExecuteQuickSelectionInputDTO",
    "ExecuteQuickSelectionOutputDTO",
    # ExecuteStrategyStockSelection
    "ExecuteStrategyStockSelectionInputDTO",
    "ExecuteStrategyStockSelectionOutputDTO",
    # ApplyUserStockPool
    "ApplyUserStockPoolInputDTO",
    "ApplyUserStockPoolOutputDTO",
    # GenerateSelectionResult
    "GenerateSelectionResultInputDTO",
    "GenerateSelectionResultOutputDTO",
    # SaveUserSelectionRecord
    "SaveUserSelectionRecordInputDTO",
    "SaveUserSelectionRecordOutputDTO",
    # GetUserSelectionRecord
    "GetUserSelectionRecordInputDTO",
    "GetUserSelectionRecordOutputDTO",
    # GetUserSelectionHistory
    "GetUserSelectionHistoryInputDTO",
    "GetUserSelectionHistoryOutputDTO",
]


