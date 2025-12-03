"""
get_indicator_cache_use_case.py - 取得指標快取 Use Case
實作取得指標快取的業務邏輯
"""

from src.contexts.indicator_engine.app.dtos.get_indicator_cache_dto import (
    GetIndicatorCacheInputDTO,
    GetIndicatorCacheOutputDTO
)
from src.contexts.indicator_engine.app.errors import IndicatorCacheError
from src.contexts.indicator_engine.domain.repositories.indicator_cache_repository import IndicatorCacheRepository
from src.contexts.indicator_engine.domain.entities.value_objects import IndicatorCacheKey
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GetIndicatorCacheUseCase:
    """
    取得指標快取 Use Case
    
    流程：
    1. 接收 indicator cache key 組成資訊
    2. 向 IndicatorCacheRepository 查詢快取
    3. 回傳快取內容（若不存在則回傳 null）
    
    錯誤：
    - IndicatorCacheError: 指標快取操作失敗
    """
    
    def __init__(
        self,
        indicator_cache_repository: IndicatorCacheRepository
    ):
        """
        初始化 GetIndicatorCacheUseCase
        
        Args:
            indicator_cache_repository: 技術指標快取儲存庫
        """
        self.indicator_cache_repository = indicator_cache_repository
    
    @handle_app_errors
    def execute(self, input_dto: GetIndicatorCacheInputDTO) -> GetIndicatorCacheOutputDTO:
        """
        執行取得指標快取流程
        
        Args:
            input_dto: 取得指標快取輸入 DTO
            
        Returns:
            GetIndicatorCacheOutputDTO: 取得指標快取輸出 DTO
            
        Raises:
            IndicatorCacheError: 指標快取操作失敗
        """
        logger.info(
            f"GetIndicatorCacheUseCase.execute - "
            f"開始查詢指標快取 symbol={input_dto.symbol} date={input_dto.date} "
            f"indicator_name={input_dto.indicator_name} params_hash={input_dto.params_hash}"
        )
        
        try:
            # 1. 建立 IndicatorCacheKey
            cache_key = IndicatorCacheKey(
                symbol=input_dto.symbol,
                date=input_dto.date,
                indicator_name=input_dto.indicator_name,
                params_hash=input_dto.params_hash
            )
            
            # 2. 向 IndicatorCacheRepository 查詢快取
            cached_indicator = self.indicator_cache_repository.get(cache_key)
            
            if cached_indicator:
                logger.info(
                    f"GetIndicatorCacheUseCase.execute - "
                    f"找到快取 symbol={input_dto.symbol} indicator_name={input_dto.indicator_name} "
                    f"value={cached_indicator.value}"
                )
                return GetIndicatorCacheOutputDTO(cached_value=cached_indicator.value)
            else:
                logger.info(
                    f"GetIndicatorCacheUseCase.execute - "
                    f"快取不存在 symbol={input_dto.symbol} indicator_name={input_dto.indicator_name}"
                )
                return GetIndicatorCacheOutputDTO(cached_value=None)
            
        except ValueError as e:
            logger.error(f"GetIndicatorCacheUseCase.execute - 建立 cache key 時發生錯誤: {str(e)}")
            raise IndicatorCacheError(f"快取 key 不合法: {str(e)}")
        except Exception as e:
            logger.error(f"GetIndicatorCacheUseCase.execute - 未預期的錯誤: {str(e)}")
            raise IndicatorCacheError(f"取得指標快取失敗: {str(e)}")








