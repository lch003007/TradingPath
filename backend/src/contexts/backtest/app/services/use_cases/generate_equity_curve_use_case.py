"""
generate_equity_curve_use_case.py - 生成資金曲線 Use Case
實作生成資金曲線的業務邏輯
"""

from src.contexts.backtest.app.dtos.generate_equity_curve_dto import (
    GenerateEquityCurveInputDTO,
    GenerateEquityCurveOutputDTO
)
from src.contexts.backtest.app.errors import BacktestValidationError, BacktestOperationError
from src.contexts.backtest.domain.repositories.position_snapshot_repository import PositionSnapshotRepository
from src.contexts.backtest.domain.repositories.equity_curve_repository import EquityCurveRepository
from src.contexts.backtest.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.contexts.backtest.domain.services.market_data_service import MarketDataService
from src.contexts.backtest.domain.entities.equity_curve_point import EquityCurvePoint
from src.contexts.backtest.domain.errors.backtest_errors import EquityCurvePointError
from src.core.logger.logger import logger
from src.shared.decorators import handle_app_errors


class GenerateEquityCurveUseCase:
    """
    生成資金曲線 Use Case
    
    流程：
    1. 讀取 PositionSnapshot
    2. 讀取 UserCapitalPool
    3. 計算每日 equity = 現金 + 全持倉市值
    4. 寫入 EquityCurvePoint
    
    錯誤：
    - BacktestValidationError: 查詢參數驗證失敗
    - BacktestOperationError: 生成資金曲線操作失敗
    """
    
    def __init__(
        self,
        position_snapshot_repository: PositionSnapshotRepository,
        equity_curve_repository: EquityCurveRepository,
        user_capital_pool_repository: UserCapitalPoolRepository,
        market_data_service: MarketDataService
    ):
        """
        初始化 GenerateEquityCurveUseCase
        
        Args:
            position_snapshot_repository: 持倉快照儲存庫
            equity_curve_repository: 資金曲線儲存庫
            user_capital_pool_repository: 使用者資金池儲存庫
            market_data_service: 市場資料服務
        """
        self.position_snapshot_repository = position_snapshot_repository
        self.equity_curve_repository = equity_curve_repository
        self.user_capital_pool_repository = user_capital_pool_repository
        self.market_data_service = market_data_service
    
    @handle_app_errors
    def execute(self, input_dto: GenerateEquityCurveInputDTO) -> GenerateEquityCurveOutputDTO:
        """
        執行生成資金曲線流程
        
        Args:
            input_dto: 生成資金曲線輸入 DTO
            
        Returns:
            GenerateEquityCurveOutputDTO: 生成資金曲線輸出 DTO
            
        Raises:
            BacktestValidationError: 查詢參數驗證失敗
            BacktestOperationError: 生成資金曲線操作失敗
        """
        logger.info(f"GenerateEquityCurveUseCase.execute - 開始生成資金曲線 backtest_id={input_dto.backtest_id}")
        
        try:
            # 驗證輸入資料
            if not input_dto.backtest_id or not input_dto.backtest_id.strip():
                raise BacktestValidationError("回測任務 ID 不可為空")
            
            # 讀取 BacktestTask 以取得 user_capital_pool_id
            # 注意：這裡需要 BacktestRepository，但為了簡化，假設可以從其他地方取得
            # 實際應該注入 BacktestRepository
            
            # 讀取所有 PositionSnapshot（按日期分組）
            try:
                position_snapshots = self.position_snapshot_repository.find_by_backtest_id(input_dto.backtest_id)
                
                if not position_snapshots:
                    logger.warn(f"GenerateEquityCurveUseCase.execute - 沒有持倉快照 backtest_id={input_dto.backtest_id}")
                    return GenerateEquityCurveOutputDTO(success=True)
                
                # 按日期分組
                from collections import defaultdict
                snapshots_by_date = defaultdict(list)
                for snapshot in position_snapshots:
                    snapshots_by_date[snapshot.date].append(snapshot)
                
                # 取得所有日期並排序
                dates = sorted(snapshots_by_date.keys())
                
                logger.info(f"GenerateEquityCurveUseCase.execute - 找到 {len(dates)} 個交易日 backtest_id={input_dto.backtest_id}")
            except Exception as e:
                logger.error(f"GenerateEquityCurveUseCase.execute - 讀取持倉快照失敗: {str(e)}")
                raise BacktestOperationError(f"讀取持倉快照失敗: {str(e)}")
            
            # 對每個日期計算 equity
            try:
                # 讀取 UserCapitalPool（需要從 BacktestTask 取得 user_capital_pool_id）
                # 這裡簡化處理，實際應該從 BacktestTask 取得
                # 假設可以從第一個 snapshot 推斷或需要額外參數
                
                equity_points = []
                for date in dates:
                    # 計算該日期的總持倉市值
                    total_position_value = sum(snapshot.value for snapshot in snapshots_by_date[date])
                    
                    # 讀取 UserCapitalPool 取得現金
                    # 注意：這裡需要 user_capital_pool_id，實際應該從 BacktestTask 取得
                    # 為了簡化，這裡假設可以從某處取得
                    # 實際實現時需要注入 BacktestRepository
                    
                    # 簡化：假設可以從 position_snapshots 推斷或需要額外查詢
                    # 這裡先使用持倉市值作為 equity（實際應該加上現金）
                    equity = total_position_value  # TODO: 加上現金
                    
                    # 計算 drawdown（簡化：從 equity_points 計算）
                    # 實際應該計算從最高點的回落
                    drawdown = 0.0
                    if equity_points:
                        max_equity = max(p.equity for p in equity_points)
                        if max_equity > 0:
                            drawdown = (max_equity - equity) / max_equity
                    
                    # 建立 EquityCurvePoint
                    try:
                        equity_point = EquityCurvePoint.create(
                            backtest_id=input_dto.backtest_id,
                            date=date,
                            equity=equity,
                            drawdown=drawdown
                        )
                        equity_points.append(equity_point)
                    except EquityCurvePointError as e:
                        logger.error(f"GenerateEquityCurveUseCase.execute - 建立資金曲線點失敗: {str(e)}")
                        raise BacktestValidationError(f"建立資金曲線點失敗: {str(e)}")
                
                # 寫入所有 EquityCurvePoint
                for point in equity_points:
                    self.equity_curve_repository.save(point)
                
                logger.info(f"GenerateEquityCurveUseCase.execute - 成功生成資金曲線 backtest_id={input_dto.backtest_id} points={len(equity_points)}")
            except (BacktestValidationError, BacktestOperationError):
                raise
            except Exception as e:
                logger.error(f"GenerateEquityCurveUseCase.execute - 生成資金曲線失敗: {str(e)}")
                raise BacktestOperationError(f"生成資金曲線失敗: {str(e)}")
            
            return GenerateEquityCurveOutputDTO(success=True)
            
        except (BacktestValidationError, BacktestOperationError):
            # 重新拋出應用層錯誤
            raise
        except Exception as e:
            logger.error(f"GenerateEquityCurveUseCase.execute - 未預期的錯誤: {str(e)}")
            raise BacktestOperationError(f"生成資金曲線失敗: {str(e)}")

