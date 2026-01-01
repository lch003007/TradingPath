"""
sql_backtest_repository.py - BacktestRepository 實作
使用 SQLAlchemy 實作 BacktestRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.backtest_tasks import BacktestTasks as BacktestTasksSchema
from src.contexts.backtest.domain.entities.backtest_task import BacktestTask as BacktestTaskEntity
from src.contexts.backtest.domain.repositories.backtest_repository import BacktestRepository
from src.core.logger.logger import logger


class SqlBacktestRepository(BaseRepository[BacktestTasksSchema], BacktestRepository):
    """
    BacktestRepository 實作
    
    繼承 BaseRepository 和實作 BacktestRepository 介面
    負責 BacktestTask 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 BacktestRepository"""
        super().__init__(BacktestTasksSchema)
    
    def find_by_id(self, backtest_id: int) -> Optional[BacktestTaskEntity]:
        """
        根據 ID 查詢回測任務
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            回測任務實體，如果不存在則返回 None
        """
        with get_session() as session:
            task_schema = session.query(BacktestTasksSchema).filter_by(backtest_id=backtest_id).first()
            
            if task_schema:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=found")
                return self._schema_to_entity(task_schema)
            else:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_strategy_id(self, strategy_id: int) -> List[BacktestTaskEntity]:
        """
        根據策略 ID 查詢回測任務列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            回測任務實體列表
        """
        with get_session() as session:
            task_schemas = session.query(BacktestTasksSchema).filter_by(strategy_id=strategy_id).all()
            tasks = [self._schema_to_entity(schema) for schema in task_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(tasks)}")
            return tasks
    
    def find_all(self) -> List[BacktestTaskEntity]:
        """
        查詢所有回測任務
        
        Returns:
            所有回測任務實體列表
        """
        with get_session() as session:
            task_schemas = session.query(BacktestTasksSchema).all()
            tasks = [self._schema_to_entity(schema) for schema in task_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(tasks)}")
            return tasks
    
    def save(self, backtest_task: BacktestTaskEntity) -> BacktestTaskEntity:
        """
        儲存回測任務（新增或更新）
        
        Args:
            backtest_task: 要儲存的回測任務實體
            
        Returns:
            儲存後的回測任務實體（包含自動生成的 backtest_id）
        """
        with get_session() as session:
            try:
                # 如果 backtest_id 為 0 或 None，表示新實體，需要插入
                if backtest_task.backtest_id == 0 or backtest_task.backtest_id is None:
                    task_schema = self._entity_to_schema(backtest_task)
                    # 設置 backtest_id 為 None，讓資料庫自動生成
                    task_schema.backtest_id = None
                    session.add(task_schema)
                    session.flush()
                    # 更新實體的 backtest_id 為資料庫生成的值
                    backtest_task.backtest_id = task_schema.backtest_id
                    logger.db_info(f"Insert success table={self.table_name} backtest_id={backtest_task.backtest_id}")
                else:
                    # 嘗試查詢現有任務
                    task_schema = session.query(BacktestTasksSchema).filter_by(
                        backtest_id=backtest_task.backtest_id
                    ).first()
                    
                    if task_schema:
                        # 更新現有任務
                        self._update_schema_from_entity(task_schema, backtest_task)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} backtest_id={backtest_task.backtest_id}")
                    else:
                        # 如果不存在但 backtest_id 不為 0，則插入（可能是在其他 session 中創建的）
                        task_schema = self._entity_to_schema(backtest_task)
                        session.add(task_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} backtest_id={backtest_task.backtest_id}")
                
                return backtest_task
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_id={backtest_task.backtest_id} error={type(e).__name__}")
                raise
    
    def delete(self, backtest_id: int) -> bool:
        """
        刪除回測任務
        
        Args:
            backtest_id: 回測任務 ID（整數）
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                task_schema = session.query(BacktestTasksSchema).filter_by(backtest_id=backtest_id).first()
                
                if task_schema:
                    session.delete(task_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} backtest_id={backtest_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} backtest_id={backtest_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, backtest_task: BacktestTaskEntity) -> BacktestTasksSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            backtest_task: Domain 實體
            
        Returns:
            ORM Schema
        """
        return BacktestTasksSchema(
            backtest_id=backtest_task.backtest_id,
            strategy_id=backtest_task.strategy_id,
            user_capital_pool_id=backtest_task.user_capital_pool_id,
            start_date=backtest_task.start_date,
            end_date=backtest_task.end_date
        )
    
    def _schema_to_entity(self, task_schema: BacktestTasksSchema) -> BacktestTaskEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            task_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return BacktestTaskEntity(
            backtest_id=task_schema.backtest_id,
            strategy_id=task_schema.strategy_id,
            user_capital_pool_id=task_schema.user_capital_pool_id,
            start_date=task_schema.start_date,
            end_date=task_schema.end_date
        )
    
    def _update_schema_from_entity(self, task_schema: BacktestTasksSchema, backtest_task: BacktestTaskEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            task_schema: ORM Schema
            backtest_task: Domain 實體
        """
        task_schema.strategy_id = backtest_task.strategy_id
        task_schema.user_capital_pool_id = backtest_task.user_capital_pool_id
        task_schema.start_date = backtest_task.start_date
        task_schema.end_date = backtest_task.end_date

