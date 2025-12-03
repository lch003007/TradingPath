"""
routes.py - StrategyLanguage API Routes
提供 StrategyLanguage Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends
from typing import List

from src.contexts.strategy_language.app import (
    CreateStrategyLogicTreeUseCase,
    ManageStrategyGroupsAndConditionsUseCase,
    ParseStrategyOperatorUseCase,
    ParseStrategyOperandUseCase,
    ValidateStrategyIntegrityUseCase,
    EvaluateStrategyConditionUseCase,
    CreateStrategyDefinitionUseCase,
    UpdateStrategyDefinitionUseCase,
    GetStrategyDefinitionUseCase,
    CreateStrategyLogicTreeInputDTO,
    CreateStrategyLogicTreeOutputDTO,
    ManageStrategyGroupsAndConditionsInputDTO,
    ManageStrategyGroupsAndConditionsOutputDTO,
    ParseStrategyOperatorInputDTO,
    ParseStrategyOperatorOutputDTO,
    ParseStrategyOperandInputDTO,
    ParseStrategyOperandOutputDTO,
    ValidateStrategyIntegrityInputDTO,
    ValidateStrategyIntegrityOutputDTO,
    EvaluateStrategyConditionInputDTO,
    EvaluateStrategyConditionOutputDTO,
    CreateStrategyDefinitionInputDTO,
    CreateStrategyDefinitionOutputDTO,
    UpdateStrategyDefinitionInputDTO,
    UpdateStrategyDefinitionOutputDTO,
    GetStrategyDefinitionInputDTO,
    GetStrategyDefinitionOutputDTO,
)

# Infra 層 Repository 實作
from src.contexts.strategy_language.infra.repositories.strategy_repository_impl import SqlStrategyRepository
from src.contexts.strategy_language.infra.repositories.strategy_group_repository_impl import SqlStrategyGroupRepository
from src.contexts.strategy_language.infra.repositories.logic_tree_repository_impl import SqlLogicTreeRepository
from src.contexts.strategy_language.infra.repositories.condition_repository_impl import SqlConditionRepository
from src.contexts.strategy_language.infra.adapters.indicator_engine_adapter import IndicatorEngineAdapter
from src.contexts.strategy_language.infra.adapters.market_data_adapter import MarketDataAdapter

# Shared API 工具
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/strategy-language",
    tags=["策略語言管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_strategy_repository() -> SqlStrategyRepository:
    """取得 Strategy Repository 依賴"""
    return SqlStrategyRepository()


def get_strategy_group_repository() -> SqlStrategyGroupRepository:
    """取得 StrategyGroup Repository 依賴"""
    return SqlStrategyGroupRepository()


def get_logic_tree_repository() -> SqlLogicTreeRepository:
    """取得 LogicTree Repository 依賴"""
    return SqlLogicTreeRepository()


def get_condition_repository() -> SqlConditionRepository:
    """取得 Condition Repository 依賴"""
    return SqlConditionRepository()


def get_indicator_engine_service() -> IndicatorEngineAdapter:
    """取得 IndicatorEngine Service 依賴"""
    return IndicatorEngineAdapter()


def get_market_data_service() -> MarketDataAdapter:
    """取得 MarketData Service 依賴"""
    return MarketDataAdapter()


def get_parse_strategy_operator_use_case() -> ParseStrategyOperatorUseCase:
    """取得 ParseStrategyOperatorUseCase 依賴"""
    return ParseStrategyOperatorUseCase()


def get_parse_strategy_operand_use_case() -> ParseStrategyOperandUseCase:
    """取得 ParseStrategyOperandUseCase 依賴"""
    return ParseStrategyOperandUseCase()


def get_create_strategy_logic_tree_use_case(
    logic_tree_repository: SqlLogicTreeRepository = Depends(get_logic_tree_repository)
) -> CreateStrategyLogicTreeUseCase:
    """取得 CreateStrategyLogicTreeUseCase 依賴"""
    return CreateStrategyLogicTreeUseCase(
        logic_tree_repository=logic_tree_repository
    )


def get_evaluate_strategy_condition_use_case(
    condition_repository: SqlConditionRepository = Depends(get_condition_repository),
    indicator_engine_service: IndicatorEngineAdapter = Depends(get_indicator_engine_service),
    market_data_service: MarketDataAdapter = Depends(get_market_data_service)
) -> EvaluateStrategyConditionUseCase:
    """取得 EvaluateStrategyConditionUseCase 依賴"""
    return EvaluateStrategyConditionUseCase(
        condition_repository=condition_repository,
        indicator_engine_service=indicator_engine_service,
        market_data_service=market_data_service
    )


def get_manage_strategy_groups_and_conditions_use_case(
    strategy_group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
    condition_repository: SqlConditionRepository = Depends(get_condition_repository)
) -> ManageStrategyGroupsAndConditionsUseCase:
    """取得 ManageStrategyGroupsAndConditionsUseCase 依賴"""
    return ManageStrategyGroupsAndConditionsUseCase(
        strategy_group_repository=strategy_group_repository,
        condition_repository=condition_repository
    )


def get_validate_strategy_integrity_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    logic_tree_repository: SqlLogicTreeRepository = Depends(get_logic_tree_repository),
    condition_repository: SqlConditionRepository = Depends(get_condition_repository)
) -> ValidateStrategyIntegrityUseCase:
    """取得 ValidateStrategyIntegrityUseCase 依賴"""
    return ValidateStrategyIntegrityUseCase(
        strategy_repository=strategy_repository,
        logic_tree_repository=logic_tree_repository,
        condition_repository=condition_repository
    )


def get_create_strategy_definition_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    strategy_group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
    condition_repository: SqlConditionRepository = Depends(get_condition_repository),
    logic_tree_repository: SqlLogicTreeRepository = Depends(get_logic_tree_repository)
) -> CreateStrategyDefinitionUseCase:
    """取得 CreateStrategyDefinitionUseCase 依賴"""
    return CreateStrategyDefinitionUseCase(
        strategy_repository=strategy_repository,
        strategy_group_repository=strategy_group_repository,
        condition_repository=condition_repository,
        logic_tree_repository=logic_tree_repository
    )


def get_update_strategy_definition_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    strategy_group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
    condition_repository: SqlConditionRepository = Depends(get_condition_repository),
    logic_tree_repository: SqlLogicTreeRepository = Depends(get_logic_tree_repository)
) -> UpdateStrategyDefinitionUseCase:
    """取得 UpdateStrategyDefinitionUseCase 依賴"""
    return UpdateStrategyDefinitionUseCase(
        strategy_repository=strategy_repository,
        strategy_group_repository=strategy_group_repository,
        condition_repository=condition_repository,
        logic_tree_repository=logic_tree_repository
    )


def get_get_strategy_definition_use_case(
    strategy_repository: SqlStrategyRepository = Depends(get_strategy_repository),
    strategy_group_repository: SqlStrategyGroupRepository = Depends(get_strategy_group_repository),
    condition_repository: SqlConditionRepository = Depends(get_condition_repository),
    logic_tree_repository: SqlLogicTreeRepository = Depends(get_logic_tree_repository)
) -> GetStrategyDefinitionUseCase:
    """取得 GetStrategyDefinitionUseCase 依賴"""
    return GetStrategyDefinitionUseCase(
        strategy_repository=strategy_repository,
        strategy_group_repository=strategy_group_repository,
        condition_repository=condition_repository,
        logic_tree_repository=logic_tree_repository
    )


@router.post(
    "/strategies/logic-trees",
    summary="建立策略邏輯樹",
    description="根據策略 ID 和邏輯樹結構建立策略邏輯樹，包含邏輯節點和條件關聯",
    response_description="建立成功後返回根邏輯節點 ID",
    responses=combine_responses(
        success_response(
            {"success": True, "root_logic_node_id": "node-001"},
            "建立成功"
        ),
        error_response(422, "StrategyLogicTreeError", "Strategy logic tree operation failed", "策略邏輯樹操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def create_strategy_logic_tree(
    request: Request,
    input_dto: CreateStrategyLogicTreeInputDTO,
    use_case: CreateStrategyLogicTreeUseCase = Depends(get_create_strategy_logic_tree_use_case)
):
    """
    建立策略邏輯樹
    
    根據策略 ID 和邏輯樹結構建立策略邏輯樹。邏輯樹用於組織策略條件的邏輯關係，
    支援 AND、OR、NOT 等邏輯運算子組合多個條件。
    
    邏輯樹節點結構：
    - **id**: 節點 ID（必填，例如 "node-001"）
    - **parent_id**: 父節點 ID（可選，根節點為 null）
    - **children_ids**: 子節點 ID 列表（必填，葉子節點為空列表）
    - **condition_id**: 關聯的條件 ID（可選，非葉子節點通常為 null）
    
    系統會驗證邏輯樹結構的完整性，確保只有一個根節點且父子關係正確。
    
    - **strategy_id**: 策略 ID（必填，例如 "strategy-001"）
    - **logic_tree**: 邏輯樹節點列表（必填）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategies/logic-trees")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("CreateStrategyLogicTreeError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategy-groups",
    summary="管理策略群組與條件",
    description="新增或更新策略群組及其關聯的策略條件",
    response_description="操作成功後返回更新後的群組 ID",
    responses=combine_responses(
        success_response(
            {"success": True, "updated_group_id": "group-001"},
            "操作成功"
        ),
        error_response(422, "StrategyGroupManagementError", "Strategy group management failed", "策略群組管理失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def manage_strategy_groups_and_conditions(
    request: Request,
    input_dto: ManageStrategyGroupsAndConditionsInputDTO,
    use_case: ManageStrategyGroupsAndConditionsUseCase = Depends(get_manage_strategy_groups_and_conditions_use_case)
):
    """
    管理策略群組與條件
    
    新增或更新策略群組及其關聯的策略條件。策略群組用於組織和管理相關的策略條件，
    方便策略的分類和維護。
    
    策略條件結構：
    - **id**: 條件 ID（可選，新增時為 null）
    - **strategy_id**: 策略 ID（必填）
    - **operator_code**: 運算子代碼（必填，例如 "GT"、"LT"、"EQ"）
    - **left_type**: 左運算元類型（必填，"CONSTANT"、"INDICATOR" 或 "FIELD"）
    - **left_value**: 左運算元值（必填）
    - **right_type**: 右運算元類型（必填）
    - **right_value**: 右運算元值（必填）
    - **logic_node_id**: 關聯的邏輯節點 ID（必填）
    
    - **group_id**: 群組 ID（可選，新增時為 null）
    - **group_name**: 群組名稱（必填，例如 "趨勢追蹤策略"）
    - **conditions**: 策略條件列表（必填）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategy-groups")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ManageStrategyGroupsAndConditionsError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategy-operators/parsed-results",
    summary="解析策略運算子",
    description="解析運算子字串並返回標準化的運算子物件",
    response_description="解析成功後返回運算子物件",
    responses=combine_responses(
        success_response(
            {"operator": {"code": "GT", "symbol": ">", "description": "大於"}},
            "解析成功"
        ),
        error_response(422, "StrategyOperatorParsingError", "Strategy operator parsing failed", "策略運算子解析失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def parse_strategy_operator(
    request: Request,
    input_dto: ParseStrategyOperatorInputDTO,
    use_case: ParseStrategyOperatorUseCase = Depends(get_parse_strategy_operator_use_case)
):
    """
    解析策略運算子
    
    解析運算子字串並返回標準化的運算子物件。支援的運算子包括：
    - **GT**: 大於 (>)
    - **GTE**: 大於等於 (>=)
    - **LT**: 小於 (<)
    - **LTE**: 小於等於 (<=)
    - **EQ**: 等於 (==)
    - **NEQ**: 不等於 (!=)
    - **AND**: 邏輯與
    - **OR**: 邏輯或
    - **NOT**: 邏輯非
    
    系統會驗證運算子字串的有效性，並返回包含代碼、符號和描述的運算子物件。
    
    - **operator_str**: 運算子字串（必填，例如 "GT"、"AND"）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategy-operators/parsed-results")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ParseStrategyOperatorError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategy-operands/resolutions",
    summary="解析策略運算元",
    description="解析運算元字串並返回標準化的運算元物件",
    response_description="解析成功後返回運算元物件",
    responses=combine_responses(
        success_response(
            {"operand": {"type": "INDICATOR", "value": "SMA(20)"}},
            "解析成功"
        ),
        error_response(422, "StrategyOperandParsingError", "Strategy operand parsing failed", "策略運算元解析失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def parse_strategy_operand(
    request: Request,
    input_dto: ParseStrategyOperandInputDTO,
    use_case: ParseStrategyOperandUseCase = Depends(get_parse_strategy_operand_use_case)
):
    """
    解析策略運算元
    
    解析運算元字串並返回標準化的運算元物件。運算元類型包括：
    - **CONSTANT**: 常數值（例如 "100.0"）
    - **INDICATOR**: 技術指標（例如 "SMA(20)"、"RSI(14)"）
    - **FIELD**: 市場資料欄位（例如 "close"、"open"、"high"、"low"、"volume"）
    
    系統會根據運算元字串的格式自動識別類型，並返回包含類型和值的運算元物件。
    
    - **operand_str**: 運算元字串（必填，例如 "CONSTANT:100.0"、"INDICATOR:SMA(20)"、"FIELD:close"）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategy-operands/resolutions")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ParseStrategyOperandError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/strategies/{strategy_id}/validation",
    summary="驗證策略完整性",
    description="驗證策略定義的完整性，包括邏輯樹結構、條件關聯等",
    response_description="驗證成功後返回驗證結果",
    responses=combine_responses(
        success_response(
            {"is_valid": True, "message": "策略定義完整且有效"},
            "驗證成功"
        ),
        success_response(
            {"is_valid": False, "message": "策略定義不完整"},
            "驗證失敗"
        ),
        error_response(404, "StrategyNotFoundError", "Strategy not found", "策略不存在"),
        error_response(422, "StrategyIntegrityValidationError", "Strategy integrity validation failed", "策略完整性驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def validate_strategy_integrity(
    request: Request,
    strategy_id: str,
    use_case: ValidateStrategyIntegrityUseCase = Depends(get_validate_strategy_integrity_use_case)
):
    """
    驗證策略完整性
    
    驗證策略定義的完整性，包括：
    - 策略實體是否存在
    - 邏輯樹結構是否完整（只有一個根節點、父子關係正確）
    - 條件與邏輯節點的關聯是否正確
    - 葉子節點是否都有關聯的條件
    - 非葉子節點是否沒有關聯條件
    
    系統會檢查所有相關的資料結構，並返回驗證結果和詳細訊息。
    
    - **strategy_id**: 策略 ID（必填，路徑參數，例如 "strategy-001"）
    """
    try:
        logger.api_info("GET", f"/strategy-language/strategies/{strategy_id}/validation")
        
        # 建立輸入 DTO（strategy_id 從路徑參數取得）
        input_dto = ValidateStrategyIntegrityInputDTO()
        
        # 呼叫 Use Case（傳入 input_dto 和 strategy_id）
        result = use_case.execute(input_dto, strategy_id)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("ValidateStrategyIntegrityError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategy-conditions/results",
    summary="評估策略條件",
    description="根據條件 ID 和股票代碼評估策略條件的真假值",
    response_description="評估成功後返回條件評估結果（布林值）",
    responses=combine_responses(
        success_response(
            {"result": True},
            "評估成功"
        ),
        error_response(404, "StrategyNotFoundError", "Strategy condition not found", "策略條件不存在"),
        error_response(500, "StrategyConditionEvaluationError", "Strategy condition evaluation failed", "策略條件評估失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def evaluate_strategy_condition(
    request: Request,
    input_dto: EvaluateStrategyConditionInputDTO,
    use_case: EvaluateStrategyConditionUseCase = Depends(get_evaluate_strategy_condition_use_case)
):
    """
    評估策略條件
    
    根據條件 ID 和股票代碼評估策略條件的真假值。系統會：
    1. 讀取策略條件（包含運算子和左右運算元）
    2. 根據運算元類型取得對應的值：
       - **CONSTANT**: 直接解析數值
       - **INDICATOR**: 呼叫指標引擎服務取得指標值
       - **FIELD**: 呼叫市場資料服務取得欄位值
    3. 根據運算子執行比較運算
    4. 返回布林值結果
    
    - **condition_id**: 策略條件 ID（必填，例如 "condition-001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategy-conditions/results")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("EvaluateStrategyConditionError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategies/definitions/create",
    summary="建立策略定義",
    description="建立完整的策略定義，包括策略、群組、條件和邏輯樹",
    response_description="建立成功後返回策略 ID",
    responses=combine_responses(
        success_response(
            {"strategy_id": "strategy-001", "success": True},
            "建立成功"
        ),
        error_response(422, "StrategyDefinitionError", "Strategy definition operation failed", "策略定義操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def create_strategy_definition(
    request: Request,
    input_dto: CreateStrategyDefinitionInputDTO,
    use_case: CreateStrategyDefinitionUseCase = Depends(get_create_strategy_definition_use_case)
):
    """
    建立策略定義
    
    建立完整的策略定義，包括：
    - **策略實體**: 策略的基本資訊（ID、名稱、群組 ID、根邏輯節點 ID）
    - **策略群組**: 策略所屬的群組
    - **策略條件**: 策略的所有條件
    - **邏輯樹**: 策略的邏輯樹結構
    
    系統會驗證策略 ID 是否已存在，確保不會重複建立。所有相關資料會在一個交易中保存。
    
    - **strategy**: 策略實體（必填）
    - **groups**: 策略群組列表（必填）
    - **conditions**: 策略條件列表（必填）
    - **logic_tree**: 邏輯樹節點列表（必填）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategies/definitions/create")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("CreateStrategyDefinitionError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/strategies/definitions/update",
    summary="更新策略定義",
    description="更新現有策略的完整定義，包括策略、群組、條件和邏輯樹",
    response_description="更新成功後返回策略 ID",
    responses=combine_responses(
        success_response(
            {"strategy_id": "strategy-001", "success": True},
            "更新成功"
        ),
        error_response(404, "StrategyNotFoundError", "Strategy not found", "策略不存在"),
        error_response(422, "StrategyDefinitionError", "Strategy definition operation failed", "策略定義操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def update_strategy_definition(
    request: Request,
    input_dto: UpdateStrategyDefinitionInputDTO,
    use_case: UpdateStrategyDefinitionUseCase = Depends(get_update_strategy_definition_use_case)
):
    """
    更新策略定義
    
    更新現有策略的完整定義，包括：
    - **策略實體**: 更新策略的基本資訊
    - **策略群組**: 更新或新增策略群組
    - **策略條件**: 更新或新增策略條件
    - **邏輯樹**: 更新邏輯樹結構
    
    系統會驗證策略是否存在，如果不存在則返回 404 錯誤。所有相關資料會在一個交易中更新。
    
    - **strategy**: 策略實體（必填，必須包含有效的策略 ID）
    - **groups**: 策略群組列表（必填）
    - **conditions**: 策略條件列表（必填）
    - **logic_tree**: 邏輯樹節點列表（必填）
    """
    try:
        logger.api_info("POST", "/strategy-language/strategies/definitions/update")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("UpdateStrategyDefinitionError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/strategies/definitions/detail",
    summary="取得策略定義",
    description="根據策略 ID 取得完整的策略定義，包括策略、群組、條件和邏輯樹",
    response_description="查詢成功後返回完整的策略定義",
    responses=combine_responses(
        success_response(
            {
                "strategy": {
                    "id": "strategy-001",
                    "name": "Golden Cross",
                    "group_id": "group-A",
                    "root_logic_node_id": "node-001",
                    "updated_at": "2023-10-26T10:00:00Z"
                },
                "groups": [
                    {"id": "group-A", "name": "Trend Following", "description": "Trend following strategies"}
                ],
                "conditions": [
                    {
                        "id": "condition-001",
                        "strategy_id": "strategy-001",
                        "operator": {"code": "GT", "symbol": ">", "description": "大於"},
                        "left_operand": {"type": "INDICATOR", "value": "SMA(20)"},
                        "right_operand": {"type": "INDICATOR", "value": "SMA(50)"},
                        "logic_node_id": "node-001-1"
                    }
                ],
                "logic_tree": [
                    {
                        "id": "node-001",
                        "parent_id": None,
                        "children_ids": ["node-001-1"],
                        "condition_id": None
                    }
                ]
            },
            "查詢成功"
        ),
        error_response(404, "StrategyNotFoundError", "Strategy not found", "策略不存在"),
        error_response(422, "StrategyDefinitionError", "Get strategy definition failed", "取得策略定義失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def get_strategy_definition(
    request: Request,
    strategy_id: str,
    use_case: GetStrategyDefinitionUseCase = Depends(get_get_strategy_definition_use_case)
):
    """
    取得策略定義
    
    根據策略 ID 取得完整的策略定義，包括：
    - **策略實體**: 策略的基本資訊
    - **策略群組**: 策略所屬的群組列表
    - **策略條件**: 策略的所有條件列表
    - **邏輯樹**: 策略的邏輯樹節點列表
    
    系統會從資料庫讀取所有相關資料，並組合成完整的策略定義返回。
    
    - **strategy_id**: 策略 ID（必填，查詢參數，例如 "strategy-001"）
    """
    try:
        logger.api_info("GET", f"/strategy-language/strategies/definitions/detail?strategy_id={strategy_id}")
        
        # 建立輸入 DTO（strategy_id 從查詢參數取得）
        input_dto = GetStrategyDefinitionInputDTO(strategy_id=strategy_id)
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GetStrategyDefinitionError", str(e))
        return api_response_with_logging(e, request)

