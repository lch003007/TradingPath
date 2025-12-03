"""
routes.py - IndicatorEngine API Routes
提供 IndicatorEngine Context 的 API 端點
"""

from fastapi import APIRouter, Request, Depends
from typing import List

from src.contexts.indicator_engine.app import (
    CalculateTechnicalIndicatorUseCase,
    CalculateDerivedFieldUseCase,
    UpdateBacktestDynamicFieldsUseCase,
    GetIndicatorCacheUseCase,
    CalculateTechnicalIndicatorInputDTO,
    CalculateTechnicalIndicatorOutputDTO,
    CalculateDerivedFieldInputDTO,
    CalculateDerivedFieldOutputDTO,
    UpdateBacktestDynamicFieldsInputDTO,
    UpdateBacktestDynamicFieldsOutputDTO,
    GetIndicatorCacheInputDTO,
    GetIndicatorCacheOutputDTO,
)
from src.contexts.indicator_engine.infra.repositories.indicator_repository_impl import SqlIndicatorRepository
from src.contexts.indicator_engine.infra.repositories.derived_field_repository_impl import SqlDerivedFieldRepository
from src.contexts.indicator_engine.infra.repositories.dynamic_field_repository_impl import SqlDynamicFieldRepository
from src.contexts.indicator_engine.infra.repositories.indicator_cache_repository_impl import InMemoryIndicatorCacheRepository
from src.contexts.market_data.infra.repositories.kline_repository_impl import SqlKlineRepository
from src.shared.api.api_wrapper import api_response_with_logging
from src.shared.api.responses import (
    success_response,
    error_response,
    combine_responses,
)
from src.core.logger.logger import logger


# 創建路由器
router = APIRouter(
    prefix="/indicator-engine",
    tags=["指標引擎管理"],
    responses=error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
)


# 依賴注入函數
def get_indicator_repository() -> SqlIndicatorRepository:
    """取得 Indicator Repository 依賴"""
    return SqlIndicatorRepository()


def get_derived_field_repository() -> SqlDerivedFieldRepository:
    """取得 Derived Field Repository 依賴"""
    return SqlDerivedFieldRepository()


def get_dynamic_field_repository() -> SqlDynamicFieldRepository:
    """取得 Dynamic Field Repository 依賴"""
    return SqlDynamicFieldRepository()


def get_indicator_cache_repository() -> InMemoryIndicatorCacheRepository:
    """取得 Indicator Cache Repository 依賴"""
    return InMemoryIndicatorCacheRepository()


def get_kline_repository() -> SqlKlineRepository:
    """取得 Kline Repository 依賴"""
    return SqlKlineRepository()


def get_calculate_technical_indicator_use_case(
    indicator_repository: SqlIndicatorRepository = Depends(get_indicator_repository),
    indicator_cache_repository: InMemoryIndicatorCacheRepository = Depends(get_indicator_cache_repository),
    kline_repository: SqlKlineRepository = Depends(get_kline_repository)
) -> CalculateTechnicalIndicatorUseCase:
    """取得 Calculate Technical Indicator Use Case 依賴"""
    return CalculateTechnicalIndicatorUseCase(
        indicator_repository=indicator_repository,
        indicator_cache_repository=indicator_cache_repository,
        kline_repository=kline_repository
    )


def get_calculate_derived_field_use_case(
    derived_field_repository: SqlDerivedFieldRepository = Depends(get_derived_field_repository),
    kline_repository: SqlKlineRepository = Depends(get_kline_repository)
) -> CalculateDerivedFieldUseCase:
    """取得 Calculate Derived Field Use Case 依賴"""
    return CalculateDerivedFieldUseCase(
        derived_field_repository=derived_field_repository,
        kline_repository=kline_repository
    )


def get_update_backtest_dynamic_fields_use_case(
    dynamic_field_repository: SqlDynamicFieldRepository = Depends(get_dynamic_field_repository)
) -> UpdateBacktestDynamicFieldsUseCase:
    """取得 Update Backtest Dynamic Fields Use Case 依賴"""
    return UpdateBacktestDynamicFieldsUseCase(
        dynamic_field_repository=dynamic_field_repository
    )


def get_get_indicator_cache_use_case(
    indicator_cache_repository: InMemoryIndicatorCacheRepository = Depends(get_indicator_cache_repository)
) -> GetIndicatorCacheUseCase:
    """取得 Get Indicator Cache Use Case 依賴"""
    return GetIndicatorCacheUseCase(
        indicator_cache_repository=indicator_cache_repository
    )


@router.post(
    "/indicator-computations/technical",
    summary="計算技術指標",
    description="根據股票代碼、日期、指標名稱和參數計算技術指標（SMA、EMA、RSI 等）",
    response_description="計算成功後返回指標值",
    responses=combine_responses(
        success_response(
            {"value": 150.5},
            "計算成功"
        ),
        error_response(422, "IndicatorCalculationError", "Technical indicator calculation failed", "技術指標計算失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def calculate_technical_indicator(
    request: Request,
    input_dto: CalculateTechnicalIndicatorInputDTO,
    use_case: CalculateTechnicalIndicatorUseCase = Depends(get_calculate_technical_indicator_use_case)
):
    """
    計算技術指標
    
    根據股票代碼、日期、指標名稱和參數計算技術指標。支援的指標類型包括：
    - **SMA** (簡單移動平均線): 需要 `period` 參數（例如 `{"period": 20}`）
    - **EMA** (指數移動平均線): 需要 `period` 參數，可選 `alpha` 參數（例如 `{"period": 20, "alpha": 0.5}`）
    - **RSI** (相對強弱指標): 需要 `period` 參數（例如 `{"period": 14}`）
    
    系統會自動查詢快取，如果快取中存在相同參數的計算結果，則直接返回快取值。
    如果快取不存在，則從 K 線資料計算指標，並將結果保存到快取和資料庫。
    
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **date**: 計算日期（必填，格式：YYYY-MM-DD）
    - **indicator_name**: 指標名稱（必填，例如 "SMA"、"EMA"、"RSI"）
    - **parameters**: 指標參數字典（必填，例如 `{"period": 20}`）
    """
    try:
        logger.api_info("POST", "/indicator-engine/indicator-computations/technical")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("CalculateTechnicalIndicatorError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/indicator-computations/derived-fields",
    summary="計算衍生欄位",
    description="根據股票代碼、日期、欄位名稱和表達式計算衍生欄位（例如價格變化率）",
    response_description="計算成功後返回衍生欄位值",
    responses=combine_responses(
        success_response(
            {"value": 0.05},
            "計算成功"
        ),
        error_response(422, "DerivedFieldCalculationError", "Derived field calculation failed", "衍生欄位計算失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def calculate_derived_field(
    request: Request,
    input_dto: CalculateDerivedFieldInputDTO,
    use_case: CalculateDerivedFieldUseCase = Depends(get_calculate_derived_field_use_case)
):
    """
    計算衍生欄位
    
    根據股票代碼、日期、欄位名稱和表達式計算衍生欄位。表達式可以使用 K 線資料的欄位：
    - **open**: 開盤價
    - **high**: 最高價
    - **low**: 最低價
    - **close**: 收盤價
    - **volume**: 成交量
    
    範例表達式：
    - `close / open - 1`：計算價格變化率
    - `(high - low) / close`：計算價格波動率
    - `volume * close`：計算成交金額
    
    系統會從資料庫取得對應日期的 K 線資料，評估表達式，並將結果保存到資料庫。
    
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **date**: 計算日期（必填，格式：YYYY-MM-DD）
    - **field_name**: 衍生欄位名稱（必填，例如 "price_change_ratio"）
    - **expression**: 計算表達式（必填，例如 "close / open - 1"）
    """
    try:
        logger.api_info("POST", "/indicator-engine/indicator-computations/derived-fields")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("CalculateDerivedFieldError", str(e))
        return api_response_with_logging(e, request)


@router.post(
    "/dynamic-fields/update-jobs",
    summary="更新回測動態欄位",
    description="根據回測規則計算並更新指定日期的動態欄位（例如部位大小、追蹤止損）",
    response_description="更新成功後返回動態欄位列表",
    responses=combine_responses(
        success_response(
            {
                "fields": [
                    {
                        "id": 1,
                        "backtest_id": "backtest_001",
                        "symbol": "AAPL",
                        "date": "2024-01-15",
                        "field_name": "position_size",
                        "value": 100.0
                    },
                    {
                        "id": 2,
                        "backtest_id": "backtest_001",
                        "symbol": "AAPL",
                        "date": "2024-01-15",
                        "field_name": "trailing_stop",
                        "value": 145.0
                    }
                ]
            },
            "更新成功"
        ),
        error_response(422, "DynamicFieldUpdateError", "Dynamic field update failed", "動態欄位更新失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def update_backtest_dynamic_fields(
    request: Request,
    input_dto: UpdateBacktestDynamicFieldsInputDTO,
    use_case: UpdateBacktestDynamicFieldsUseCase = Depends(get_update_backtest_dynamic_fields_use_case)
):
    """
    更新回測動態欄位
    
    根據回測規則計算並更新指定日期的動態欄位。動態欄位是回測過程中會隨時間改變的欄位，
    例如：
    - **position_size**: 部位大小（持倉數量）
    - **trailing_stop**: 追蹤止損價格
    
    系統會根據回測策略和歷史資料計算該日期的動態欄位值，並將結果保存到資料庫。
    
    - **backtest_id**: 回測 ID（必填，例如 "backtest_001"）
    - **symbol**: 股票代碼（必填，例如 "AAPL"）
    - **date**: 日期（必填，格式：YYYY-MM-DD）
    """
    try:
        logger.api_info("POST", "/indicator-engine/dynamic-fields/update-jobs")
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 將 DynamicField 實體轉換為字典
        fields_data = []
        for field in result.fields:
            fields_data.append({
                "id": field.id if hasattr(field, 'id') else 0,
                "backtest_id": field.backtest_id,
                "symbol": field.symbol,
                "date": field.date.isoformat() if hasattr(field.date, 'isoformat') else str(field.date),
                "field_name": field.field_name,
                "value": field.value
            })
        
        # 使用 API 回應包裝器
        return api_response_with_logging({"fields": fields_data}, request)
        
    except Exception as e:
        logger.api_error("UpdateBacktestDynamicFieldsError", str(e))
        return api_response_with_logging(e, request)


@router.get(
    "/indicator-cache/items",
    summary="取得指標快取",
    description="根據快取 key 查詢指標快取中的值",
    response_description="查詢成功後返回快取值（如果不存在則返回 null）",
    responses=combine_responses(
        success_response(
            {"cached_value": 150.5},
            "查詢成功"
        ),
        success_response(
            {"cached_value": None},
            "快取未命中"
        ),
        error_response(500, "IndicatorCacheError", "Indicator cache operation failed", "指標快取操作失敗"),
        error_response(422, "ValidationError", "Invalid input data", "輸入資料驗證失敗"),
        error_response(500, "InternalServerError", "Internal server error", "內部伺服器錯誤")
    )
)
async def get_indicator_cache(
    request: Request,
    symbol: str,
    date: str,
    indicator_name: str,
    params_hash: str,
    use_case: GetIndicatorCacheUseCase = Depends(get_get_indicator_cache_use_case)
):
    """
    取得指標快取
    
    根據快取 key 組成資訊（股票代碼、日期、指標名稱、參數 hash）查詢指標快取中的值。
    如果快取中存在該 key，則返回快取值；如果不存在，則返回 null。
    
    此端點用於檢查特定指標計算結果是否已存在於快取中，避免重複計算。
    
    - **symbol**: 股票代碼（必填，查詢參數，例如 "AAPL"）
    - **date**: 日期（必填，查詢參數，格式：YYYY-MM-DD）
    - **indicator_name**: 指標名稱（必填，查詢參數，例如 "SMA"）
    - **params_hash**: 參數 hash（必填，查詢參數，例如 "abc123def456"）
    """
    try:
        logger.api_info("GET", "/indicator-engine/indicator-cache/items")
        
        # 建立輸入 DTO（從查詢參數）
        from datetime import datetime
        input_dto = GetIndicatorCacheInputDTO(
            symbol=symbol,
            date=datetime.strptime(date, "%Y-%m-%d").date(),
            indicator_name=indicator_name,
            params_hash=params_hash
        )
        
        # 呼叫 Use Case
        result = use_case.execute(input_dto)
        
        # 使用 API 回應包裝器
        return api_response_with_logging(result.model_dump(), request)
        
    except Exception as e:
        logger.api_error("GetIndicatorCacheError", str(e))
        return api_response_with_logging(e, request)








