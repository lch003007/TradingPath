"""
sql_strategy_monitor_task_repository.py - StrategyMonitorTask Repository 實作
使用 SQLAlchemy 實作 StrategyMonitorTaskRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.alert.infra.schema.strategy_monitor_tasks import StrategyMonitorTasks as StrategyMonitorTasksSchema
from src.contexts.alert.domain.entities.strategy_monitor_task import StrategyMonitorTask as StrategyMonitorTaskEntity
from src.contexts.alert.domain.repositories.strategy_monitor_task_repository import StrategyMonitorTaskRepository
from src.core.logger.logger import logger


class SqlStrategyMonitorTaskRepository(BaseRepository[StrategyMonitorTasksSchema], StrategyMonitorTaskRepository):
    """
    StrategyMonitorTask Repository 實作
    
    繼承 BaseRepository 和實作 StrategyMonitorTaskRepository 介面
    負責 StrategyMonitorTask 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 StrategyMonitorTask Repository"""
        super().__init__(StrategyMonitorTasksSchema)
    
    def find_by_id(self, task_id: int) -> Optional[StrategyMonitorTaskEntity]:
        """
        根據 ID 查詢策略監督任務
        
        Args:
            task_id: 任務 ID（整數）
            
        Returns:
            策略監督任務實體，如果不存在則返回 None
        """
        with get_session() as session:
            task_schema = session.query(StrategyMonitorTasksSchema).filter_by(task_id=task_id).first()
            
            if task_schema:
                logger.db_info(f"Fetch by task_id={task_id} table={self.table_name} result=found")
                return self._schema_to_entity(task_schema)
            else:
                logger.db_info(f"Fetch by task_id={task_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_monitor_config_id(self, monitor_config_id: int) -> Optional[StrategyMonitorTaskEntity]:
        """
        根據監督設定 ID 查詢策略監督任務
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            策略監督任務實體，如果不存在則返回 None
        """
        with get_session() as session:
            task_schema = session.query(StrategyMonitorTasksSchema).filter_by(
                monitor_config_id=monitor_config_id
            ).first()
            
            if task_schema:
                logger.db_info(f"Query by monitor_config_id={monitor_config_id} table={self.table_name} result=found")
                return self._schema_to_entity(task_schema)
            else:
                logger.db_info(f"Query by monitor_config_id={monitor_config_id} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[StrategyMonitorTaskEntity]:
        """
        查詢所有策略監督任務
        
        Returns:
            所有策略監督任務實體列表
        """
        with get_session() as session:
            task_schemas = session.query(StrategyMonitorTasksSchema).all()
            tasks = [self._schema_to_entity(schema) for schema in task_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(tasks)}")
            return tasks
    
    def save(self, task: StrategyMonitorTaskEntity) -> StrategyMonitorTaskEntity:
        """
        儲存策略監督任務（新增或更新）
        
        Args:
            task: 要儲存的策略監督任務實體
            
        Returns:
            儲存後的策略監督任務實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 task_id 為 0 或 None，表示新實體，需要插入
                if task.task_id == 0 or task.task_id is None:
                    task_schema = self._entity_to_schema(task)
                    # 設置 task_id 為 None，讓資料庫自動生成
                    task_schema.task_id = None
                    session.add(task_schema)
                    session.flush()
                    # 更新實體的 task_id 為資料庫生成的值
                    task.task_id = task_schema.task_id
                    logger.db_info(f"Insert success table={self.table_name} task_id={task.task_id}")
                else:
                    # 嘗試查詢現有任務
                    task_schema = session.query(StrategyMonitorTasksSchema).filter_by(task_id=task.task_id).first()
                    
                    if task_schema:
                        # 更新現有任務
                        self._update_schema_from_entity(task_schema, task)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} task_id={task.task_id}")
                    else:
                        # 如果不存在但 task_id 不為 0，則插入（可能是在其他 session 中創建的）
                        task_schema = self._entity_to_schema(task)
                        session.add(task_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} task_id={task.task_id}")
                
                return task
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} task_id={task.task_id} error={type(e).__name__}")
                raise
    
    def delete(self, task_id: int) -> bool:
        """
        刪除策略監督任務
        
        Args:
            task_id: 任務 ID（整數）
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                task_schema = session.query(StrategyMonitorTasksSchema).filter_by(task_id=task_id).first()
                
                if task_schema:
                    session.delete(task_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} task_id={task_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} task_id={task_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} task_id={task_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, task: StrategyMonitorTaskEntity) -> StrategyMonitorTasksSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            task: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StrategyMonitorTasksSchema(
            task_id=task.task_id,
            monitor_config_id=task.monitor_config_id,
            last_executed_at=task.last_executed_at
        )
    
    def _schema_to_entity(self, task_schema: StrategyMonitorTasksSchema) -> StrategyMonitorTaskEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            task_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return StrategyMonitorTaskEntity(
            task_id=task_schema.task_id,
            monitor_config_id=task_schema.monitor_config_id,
            last_executed_at=task_schema.last_executed_at
        )
    
    def _update_schema_from_entity(self, task_schema: StrategyMonitorTasksSchema, task: StrategyMonitorTaskEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            task_schema: ORM Schema
            task: Domain 實體
        """
        task_schema.monitor_config_id = task.monitor_config_id
        task_schema.last_executed_at = task.last_executed_at


