"""
sql_backtest_capital_config_repository.py - BacktestCapitalConfigRepository 實作
使用 SQLAlchemy 實作 BacktestCapitalConfigRepository 介面
"""

from typing import Optional, List
from datetime import datetime
from decimal import Decimal

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.backtest_capital_config import BacktestCapitalConfig as BacktestCapitalConfigSchema
from src.contexts.backtest.domain.entities.backtest_capital_config import BacktestCapitalConfig as BacktestCapitalConfigEntity
from src.contexts.backtest.domain.repositories.backtest_capital_config_repository import BacktestCapitalConfigRepository
from src.core.logger.logger import logger


class SqlBacktestCapitalConfigRepository(BaseRepository[BacktestCapitalConfigSchema], BacktestCapitalConfigRepository):
    """
    BacktestCapitalConfigRepository 實作
    
    繼承 BaseRepository 和實作 BacktestCapitalConfigRepository 介面
    負責 BacktestCapitalConfig 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 BacktestCapitalConfigRepository"""
        super().__init__(BacktestCapitalConfigSchema)
    
    def find_by_id(self, config_id: int, include_deleted: bool = False) -> Optional[BacktestCapitalConfigEntity]:
        """
        根據 ID 查詢回測資金設定
        
        Args:
            config_id: 設定 ID（整數）
            include_deleted: 是否包含已刪除的設定（預設為 False）
            
        Returns:
            回測資金設定實體，如果不存在則返回 None
        """
        with get_session() as session:
            query = session.query(BacktestCapitalConfigSchema).filter_by(id=config_id)
            
            if not include_deleted:
                query = query.filter(BacktestCapitalConfigSchema.deleted_at.is_(None))
            
            config_schema = query.first()
            
            if config_schema:
                logger.db_info(f"Fetch by id={config_id} table={self.table_name} result=found")
                return self._schema_to_entity(config_schema)
            else:
                logger.db_info(f"Fetch by id={config_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(self, user_id: int, include_deleted: bool = False) -> List[BacktestCapitalConfigEntity]:
        """
        根據使用者 ID 查詢所有回測資金設定
        
        Args:
            user_id: 使用者 ID（整數）
            include_deleted: 是否包含已刪除的設定（預設為 False）
            
        Returns:
            回測資金設定實體列表
        """
        with get_session() as session:
            query = session.query(BacktestCapitalConfigSchema).filter_by(user_id=user_id)
            
            if not include_deleted:
                query = query.filter(BacktestCapitalConfigSchema.deleted_at.is_(None))
            
            config_schemas = query.all()
            configs = [self._schema_to_entity(schema) for schema in config_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(configs)}")
            return configs
    
    def save(self, config: BacktestCapitalConfigEntity) -> BacktestCapitalConfigEntity:
        """
        儲存回測資金設定（新增或更新）
        
        Args:
            config: 要儲存的回測資金設定實體
            
        Returns:
            儲存後的回測資金設定實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 id 為 0 或 None，表示新實體，需要插入
                if config.id == 0 or config.id is None:
                    config_schema = self._entity_to_schema(config)
                    # 設置 id 為 None，讓資料庫自動生成
                    config_schema.id = None
                    session.add(config_schema)
                    session.flush()
                    # 更新實體的 id 為資料庫生成的值
                    config.id = config_schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={config.id}")
                else:
                    # 更新現有實體
                    config_schema = session.query(BacktestCapitalConfigSchema).filter_by(id=config.id).first()
                    if config_schema:
                        # 更新欄位
                        config_schema.user_id = config.user_id
                        config_schema.name = config.name
                        config_schema.initial_capital = config.initial_capital
                        config_schema.created_at = config.created_at
                        config_schema.updated_at = config.updated_at
                        config_schema.deleted_at = config.deleted_at
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={config.id}")
                    else:
                        raise ValueError(f"Config with id={config.id} not found")
                
                # 注意：commit 由 get_session() context manager 自動處理
                return config
                
            except Exception as e:
                logger.db_error(f"Save failed table={self.table_name} id={config.id} error={type(e).__name__}: {str(e)}")
                raise
    
    def soft_delete(self, config_id: int) -> bool:
        """
        軟刪除回測資金設定（設定 deleted_at）
        
        Args:
            config_id: 設定 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                config_schema = session.query(BacktestCapitalConfigSchema).filter_by(id=config_id).first()
                if config_schema:
                    config_schema.deleted_at = datetime.utcnow()
                    config_schema.updated_at = datetime.utcnow()
                    session.flush()
                    # 注意：commit 由 get_session() context manager 自動處理
                    logger.db_info(f"Soft delete success table={self.table_name} id={config_id}")
                    return True
                else:
                    logger.db_info(f"Soft delete failed table={self.table_name} id={config_id} reason=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Soft delete failed table={self.table_name} id={config_id} error={type(e).__name__}: {str(e)}")
                raise
    
    def _schema_to_entity(self, schema: BacktestCapitalConfigSchema) -> BacktestCapitalConfigEntity:
        """
        將 Schema 轉換為 Entity
        
        Args:
            schema: BacktestCapitalConfigSchema 實例
            
        Returns:
            BacktestCapitalConfigEntity 實例
        """
        return BacktestCapitalConfigEntity(
            id=schema.id,
            user_id=schema.user_id,
            name=schema.name,
            initial_capital=Decimal(str(schema.initial_capital)),
            created_at=schema.created_at,
            updated_at=schema.updated_at,
            deleted_at=schema.deleted_at
        )
    
    def _entity_to_schema(self, entity: BacktestCapitalConfigEntity) -> BacktestCapitalConfigSchema:
        """
        將 Entity 轉換為 Schema
        
        Args:
            entity: BacktestCapitalConfigEntity 實例
            
        Returns:
            BacktestCapitalConfigSchema 實例
        """
        return BacktestCapitalConfigSchema(
            id=entity.id if entity.id != 0 else None,
            user_id=entity.user_id,
            name=entity.name,
            initial_capital=entity.initial_capital,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at
        )

