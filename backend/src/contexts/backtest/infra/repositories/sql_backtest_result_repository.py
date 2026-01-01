"""
sql_backtest_result_repository.py - BacktestResultRepository 實作
使用 SQLAlchemy 實作 BacktestResultRepository 介面
"""

from typing import Optional
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.backtest_results import BacktestResults as BacktestResultsSchema
from src.contexts.backtest.domain.entities.backtest_result import BacktestResult as BacktestResultEntity
from src.contexts.backtest.domain.repositories.backtest_result_repository import BacktestResultRepository
from src.core.logger.logger import logger


class SqlBacktestResultRepository(BaseRepository[BacktestResultsSchema], BacktestResultRepository):
    """
    BacktestResultRepository 實作
    
    繼承 BaseRepository 和實作 BacktestResultRepository 介面
    負責 BacktestResult 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 BacktestResultRepository"""
        super().__init__(BacktestResultsSchema)
    
    def save(self, backtest_result: BacktestResultEntity) -> BacktestResultEntity:
        """
        儲存回測結果（新增或更新）
        
        Args:
            backtest_result: 要儲存的回測結果實體
            
        Returns:
            儲存後的回測結果實體
        """
        with get_session() as session:
            try:
                result_schema = session.query(BacktestResultsSchema).filter_by(
                    backtest_id=backtest_result.backtest_id
                ).first()
                
                if result_schema:
                    # 更新現有結果
                    self._update_schema_from_entity(result_schema, backtest_result)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} backtest_id={backtest_result.backtest_id}")
                else:
                    # 新增結果
                    result_schema = self._entity_to_schema(backtest_result)
                    session.add(result_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} backtest_id={backtest_result.backtest_id}")
                
                return backtest_result
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_id={backtest_result.backtest_id} error={type(e).__name__}")
                raise
    
    def find_by_backtest_id(self, backtest_id: int) -> Optional[BacktestResultEntity]:
        """
        根據回測任務 ID 查詢回測結果
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            回測結果實體，如果不存在則返回 None
        """
        with get_session() as session:
            result_schema = session.query(BacktestResultsSchema).filter_by(backtest_id=backtest_id).first()
            
            if result_schema:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=found")
                return self._schema_to_entity(result_schema)
            else:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=not_found")
                return None
    
    def delete(self, backtest_id: int) -> bool:
        """
        刪除回測結果
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                result_schema = session.query(BacktestResultsSchema).filter_by(backtest_id=backtest_id).first()
                
                if result_schema:
                    session.delete(result_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} backtest_id={backtest_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} backtest_id={backtest_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise

    def find_by_filters(
        self,
        min_win_rate: float = None,
        max_max_drawdown: float = None,
        min_total_return: float = None,
        min_annualized_return: float = None,
        min_max_single_gain: float = None,
        max_max_single_loss: float = None,
    ) -> list:
        """
        依多條件篩選回測結果
        """
        with get_session() as session:
            query = session.query(BacktestResultsSchema)
            if min_win_rate is not None:
                query = query.filter(BacktestResultsSchema.win_rate >= min_win_rate)
            if max_max_drawdown is not None:
                query = query.filter(BacktestResultsSchema.max_drawdown <= max_max_drawdown)
            if min_total_return is not None:
                query = query.filter(BacktestResultsSchema.total_return >= min_total_return)
            if min_annualized_return is not None:
                query = query.filter(BacktestResultsSchema.annualized_return >= min_annualized_return)
            if min_max_single_gain is not None:
                query = query.filter(BacktestResultsSchema.max_single_gain >= min_max_single_gain)
            if max_max_single_loss is not None:
                query = query.filter(BacktestResultsSchema.max_single_loss <= max_max_single_loss)
            
            results = query.all()
            logger.db_info(f"Query backtest_results with filters count={len(results)}")
            return [self._schema_to_entity(r) for r in results]
    
    def _entity_to_schema(self, backtest_result: BacktestResultEntity) -> BacktestResultsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            backtest_result: Domain 實體
            
        Returns:
            ORM Schema
        """
        return BacktestResultsSchema(
            backtest_id=backtest_result.backtest_id,
            win_rate=backtest_result.win_rate,
            max_drawdown=backtest_result.max_drawdown,
            total_return=backtest_result.total_return,
            annualized_return=backtest_result.annualized_return,
            max_single_gain=backtest_result.max_single_gain,
            max_single_loss=backtest_result.max_single_loss,
        )
    
    def _schema_to_entity(self, result_schema: BacktestResultsSchema) -> BacktestResultEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            result_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return BacktestResultEntity(
            backtest_id=result_schema.backtest_id,
            win_rate=result_schema.win_rate,
            max_drawdown=result_schema.max_drawdown,
            total_return=result_schema.total_return,
            annualized_return=result_schema.annualized_return,
            max_single_gain=result_schema.max_single_gain,
            max_single_loss=result_schema.max_single_loss,
        )
    
    def _update_schema_from_entity(self, result_schema: BacktestResultsSchema, backtest_result: BacktestResultEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            result_schema: ORM Schema
            backtest_result: Domain 實體
        """
        result_schema.win_rate = backtest_result.win_rate
        result_schema.max_drawdown = backtest_result.max_drawdown
        result_schema.total_return = backtest_result.total_return
        result_schema.annualized_return = backtest_result.annualized_return
        result_schema.max_single_gain = backtest_result.max_single_gain
        result_schema.max_single_loss = backtest_result.max_single_loss

