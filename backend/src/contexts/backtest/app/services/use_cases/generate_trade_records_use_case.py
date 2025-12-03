"""
generate_trade_records_use_case.py - 生成交易紀錄 Use Case
實作生成交易紀錄的業務邏輯
"""

from src.contexts.backtest.app.dtos.generate_trade_records_dto import (
    GenerateTradeRecordsInputDTO,
    GenerateTradeRecordsOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GenerateTradeRecordsUseCase:
    """
    生成交易紀錄 Use Case
    
    流程：
    1. 取得全部 TradeRecord
    2. 依日期排序
    
    錯誤：
    - BacktestValidationError: 查詢參數驗證失敗
    - BacktestOperationError: 生成交易紀錄操作失敗
    """
    
    def __init__(self, trade_record_repository: TradeRecordRepository):
        """
        初始化 GenerateTradeRecordsUseCase
        
        Args:
            trade_record_repository: 交易紀錄儲存庫
        """
        self.trade_record_repository = trade_record_repository
    
    @handle_app_errors
    def execute(self, input_dto: GenerateTradeRecordsInputDTO) -> GenerateTradeRecordsOutputDTO:
        """
        執行生成交易紀錄流程
        
        Args:
            input_dto: 生成交易紀錄輸入 DTO
            
        Returns:
            GenerateTradeRecordsOutputDTO: 生成交易紀錄輸出 DTO
            
        Raises:
            BacktestValidationError: 查詢參數驗證失敗
            BacktestOperationError: 生成交易紀錄操作失敗
        """
        logger.info(f"GenerateTradeRecordsUseCase.execute - 開始生成交易紀錄 backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            # 取得全部 TradeRecord
            try:
                trade_records = self.trade_record_repository.find_by_backtest_id(input_dto.backtest_id)
                
                # 依日期排序（Repository 已按日期排序）
                # 如果 Repository 未排序，可以在這裡排序
                # trade_records.sort(key=lambda r: (r.date, r.symbol))
                
                logger.info(f"GenerateTradeRecordsUseCase.execute - 成功取得交易紀錄 backtest_id={input_dto.backtest_id} count={len(trade_records)}")
            except Exception as e:
                logger.error(f"GenerateTradeRecordsUseCase.execute - 查詢失敗: {str(e)}")
                raise BacktestOperationError(f"生成交易紀錄失敗: {str(e)}")
            
            # 回傳交易紀錄列表
            return GenerateTradeRecordsOutputDTO(records=trade_records)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"GenerateTradeRecordsUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"生成交易紀錄失敗: {str(e)}")

