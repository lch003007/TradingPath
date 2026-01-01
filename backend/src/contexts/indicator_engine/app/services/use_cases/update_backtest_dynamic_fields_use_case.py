"""
update_backtest_dynamic_fields_use_case.py - 更新回測動態欄位 Use Case
實作更新回測動態欄位的業務邏輯
"""

from typing import List
from src.contexts.indicator_engine.app.dtos.update_backtest_dynamic_fields_dto import (
    UpdateBacktestDynamicFieldsInputDTO,
    UpdateBacktestDynamicFieldsOutputDTO
)
from src.contexts.indicator_engine.app.errors import DynamicFieldUpdateError
from src.contexts.indicator_engine.domain.repositories.dynamic_field_repository import DynamicFieldRepository
from src.contexts.indicator_engine.domain.entities.dynamic_field import DynamicField
from src.contexts.indicator_engine.domain.errors import DynamicFieldUpdateError as DomainDynamicFieldUpdateError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class UpdateBacktestDynamicFieldsUseCase:
    """
    更新回測動態欄位 Use Case
    
    流程：
    1. 接收 backtestId、symbol、date
    2. 依照回測規則計算該日期的動態欄位（例如部位變化）
    3. 寫入 DynamicFieldRepository
    4. 回傳更新後動態欄位列表
    
    錯誤：
    - DynamicFieldUpdateError: 動態欄位更新失敗
    """
    
    def __init__(
        self,
        dynamic_field_repository: DynamicFieldRepository
    ):
        """
        初始化 UpdateBacktestDynamicFieldsUseCase
        
        Args:
            dynamic_field_repository: 動態欄位儲存庫
        """
        self.dynamic_field_repository = dynamic_field_repository
    
    def _calculate_dynamic_fields(
        self,
        backtest_id: int,
        symbol: str,
        date
    ) -> List[DynamicField]:
        """
        依照回測規則計算動態欄位
        
        注意：這是簡化版的實作，實際的回測規則應由 Domain Service 或專門的回測引擎處理
        此處僅提供基本的動態欄位計算邏輯
        
        Args:
            backtest_id: 回測 ID
            symbol: 股票代碼
            date: 日期
            
        Returns:
            動態欄位實體列表
            
        Raises:
            DynamicFieldUpdateError: 計算失敗
        """
        try:
            # 取得該回測在該日期之前的動態欄位（用於計算新的動態欄位值）
            existing_fields = self.dynamic_field_repository.find_by_backtest_and_symbol_and_date(
                backtest_id=backtest_id,
                symbol=symbol,
                date=date,
                field_name=None
            )
            
            # 簡化版：建立基本的動態欄位
            # 實際實作應根據回測策略計算
            dynamic_fields = []
            
            # 計算 position_size（部位大小）
            # 簡化版：預設為 100
            position_size = 100.0
            if existing_fields:
                # 如果有現有欄位，可以根據策略調整
                for field in existing_fields:
                    if field.field_name == "position_size":
                        position_size = field.value
                        break
            
            position_size_field = DynamicField.create(
                backtest_id=backtest_id,
                symbol=symbol,
                date=date,
                field_name="position_size",
                value=position_size
            )
            dynamic_fields.append(position_size_field)
            
            # 計算 trailing_stop（追蹤停損）
            # 簡化版：預設為 0（表示未設定）
            trailing_stop = 0.0
            if existing_fields:
                for field in existing_fields:
                    if field.field_name == "trailing_stop":
                        trailing_stop = field.value
                        break
            
            trailing_stop_field = DynamicField.create(
                backtest_id=backtest_id,
                symbol=symbol,
                date=date,
                field_name="trailing_stop",
                value=trailing_stop
            )
            dynamic_fields.append(trailing_stop_field)
            
            return dynamic_fields
            
        except Exception as e:
            logger.error(f"UpdateBacktestDynamicFieldsUseCase._calculate_dynamic_fields - 計算動態欄位時發生錯誤: {str(e)}")
            raise DynamicFieldUpdateError(f"計算動態欄位失敗: {str(e)}")
    
    @handle_app_errors
    def execute(self, input_dto: UpdateBacktestDynamicFieldsInputDTO) -> UpdateBacktestDynamicFieldsOutputDTO:
        """
        執行更新回測動態欄位流程
        
        Args:
            input_dto: 更新回測動態欄位輸入 DTO
            
        Returns:
            UpdateBacktestDynamicFieldsOutputDTO: 更新回測動態欄位輸出 DTO
            
        Raises:
            DynamicFieldUpdateError: 動態欄位更新失敗
        """
        logger.info(
            f"UpdateBacktestDynamicFieldsUseCase.execute - "
            f"開始更新回測動態欄位 backtest_id={input_dto.backtest_id} "
            f"symbol={input_dto.symbol} date={input_dto.date}"
        )
        
        try:
            # 1. 依照回測規則計算該日期的動態欄位
            dynamic_fields = self._calculate_dynamic_fields(
                backtest_id=input_dto.backtest_id,
                symbol=input_dto.symbol,
                date=input_dto.date
            )
            
            # 2. 寫入 DynamicFieldRepository
            saved_fields = []
            for field in dynamic_fields:
                try:
                    saved_field = self.dynamic_field_repository.save(field)
                    saved_fields.append(saved_field)
                    logger.info(
                        f"UpdateBacktestDynamicFieldsUseCase.execute - "
                        f"已保存動態欄位 backtest_id={input_dto.backtest_id} "
                        f"field_name={field.field_name} value={field.value}"
                    )
                except Exception as e:
                    logger.error(
                        f"UpdateBacktestDynamicFieldsUseCase.execute - "
                        f"保存動態欄位 {field.field_name} 時發生錯誤: {str(e)}"
                    )
                    # 繼續處理其他欄位，不中斷整個流程
                    continue
            
            if not saved_fields:
                raise DynamicFieldUpdateError("未能保存任何動態欄位")
            
            logger.info(
                f"UpdateBacktestDynamicFieldsUseCase.execute - "
                f"成功更新 {len(saved_fields)} 個動態欄位 backtest_id={input_dto.backtest_id}"
            )
            
            return UpdateBacktestDynamicFieldsOutputDTO(fields=saved_fields)
            
        except DomainDynamicFieldUpdateError as e:
            logger.error(f"UpdateBacktestDynamicFieldsUseCase.execute - DomainDynamicFieldUpdateError: {str(e)}")
            raise DynamicFieldUpdateError(f"動態欄位更新失敗: {str(e)}")
        except DynamicFieldUpdateError:
            raise
        except Exception as e:
            logger.error(f"UpdateBacktestDynamicFieldsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise DynamicFieldUpdateError(f"更新回測動態欄位失敗: {str(e)}")

