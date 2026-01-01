"""
sql_monitor_config_repository.py - MonitorConfig Repository 實作
使用 SQLAlchemy 實作 MonitorConfigRepository 介面
"""

import json
from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.alert.infra.schema.monitor_configs import MonitorConfigs as MonitorConfigsSchema
from src.contexts.alert.domain.entities.monitor_config import MonitorConfig as MonitorConfigEntity
from src.contexts.alert.domain.repositories.monitor_config_repository import MonitorConfigRepository
from src.contexts.alert.domain.entities.value_objects.execution_frequency import ExecutionFrequency
from src.core.logger.logger import logger


class SqlMonitorConfigRepository(BaseRepository[MonitorConfigsSchema], MonitorConfigRepository):
    """
    MonitorConfig Repository 實作
    
    繼承 BaseRepository 和實作 MonitorConfigRepository 介面
    負責 MonitorConfig 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 MonitorConfig Repository"""
        super().__init__(MonitorConfigsSchema)
    
    def find_by_id(self, monitor_config_id: int) -> Optional[MonitorConfigEntity]:
        """
        根據 ID 查詢監督設定
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            監督設定實體，如果不存在則返回 None
        """
        with get_session() as session:
            config_schema = session.query(MonitorConfigsSchema).filter_by(
                monitor_config_id=monitor_config_id
            ).first()
            
            if config_schema:
                logger.db_info(f"Fetch by monitor_config_id={monitor_config_id} table={self.table_name} result=found")
                return self._schema_to_entity(config_schema)
            else:
                logger.db_info(f"Fetch by monitor_config_id={monitor_config_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(self, user_id: int) -> List[MonitorConfigEntity]:
        """
        根據使用者 ID 查詢監督設定列表
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            監督設定實體列表
        """
        with get_session() as session:
            config_schemas = session.query(MonitorConfigsSchema).filter_by(user_id=user_id).all()
            configs = [self._schema_to_entity(schema) for schema in config_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(configs)}")
            return configs
    
    def find_by_strategy_id(self, strategy_id: int) -> List[MonitorConfigEntity]:
        """
        根據策略 ID 查詢監督設定列表
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            監督設定實體列表
        """
        with get_session() as session:
            config_schemas = session.query(MonitorConfigsSchema).filter_by(strategy_id=strategy_id).all()
            configs = [self._schema_to_entity(schema) for schema in config_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(configs)}")
            return configs
    
    def find_all(self) -> List[MonitorConfigEntity]:
        """
        查詢所有監督設定
        
        Returns:
            所有監督設定實體列表
        """
        with get_session() as session:
            config_schemas = session.query(MonitorConfigsSchema).all()
            configs = [self._schema_to_entity(schema) for schema in config_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(configs)}")
            return configs
    
    def save(self, monitor_config: MonitorConfigEntity) -> MonitorConfigEntity:
        """
        儲存監督設定（新增或更新）
        
        Args:
            monitor_config: 要儲存的監督設定實體
            
        Returns:
            儲存後的監督設定實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 monitor_config_id 為 0 或 None，表示新實體，需要插入
                if monitor_config.monitor_config_id == 0 or monitor_config.monitor_config_id is None:
                    config_schema = self._entity_to_schema(monitor_config)
                    # 設置 monitor_config_id 為 None，讓資料庫自動生成
                    config_schema.monitor_config_id = None
                    session.add(config_schema)
                    session.flush()
                    # 更新實體的 monitor_config_id 為資料庫生成的值
                    monitor_config.monitor_config_id = config_schema.monitor_config_id
                    logger.db_info(f"Insert success table={self.table_name} monitor_config_id={monitor_config.monitor_config_id}")
                else:
                    # 嘗試查詢現有監督設定
                    config_schema = session.query(MonitorConfigsSchema).filter_by(
                        monitor_config_id=monitor_config.monitor_config_id
                    ).first()
                    
                    if config_schema:
                        # 更新現有監督設定
                        self._update_schema_from_entity(config_schema, monitor_config)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} monitor_config_id={monitor_config.monitor_config_id}")
                    else:
                        # 如果不存在但 monitor_config_id 不為 0，則插入（可能是在其他 session 中創建的）
                        config_schema = self._entity_to_schema(monitor_config)
                        session.add(config_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} monitor_config_id={monitor_config.monitor_config_id}")
                
                return monitor_config
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} monitor_config_id={monitor_config.monitor_config_id} error={type(e).__name__}")
                raise
    
    def delete(self, monitor_config_id: int) -> bool:
        """
        刪除監督設定
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                config_schema = session.query(MonitorConfigsSchema).filter_by(
                    monitor_config_id=monitor_config_id
                ).first()
                
                if config_schema:
                    session.delete(config_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} monitor_config_id={monitor_config_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} monitor_config_id={monitor_config_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} monitor_config_id={monitor_config_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, monitor_config: MonitorConfigEntity) -> MonitorConfigsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            monitor_config: Domain 實體
            
        Returns:
            ORM Schema
        """
        # 將 symbols 列表序列化為 JSON 字串
        symbols_json = json.dumps(monitor_config.symbols) if monitor_config.symbols else None
        
        # 將 snapshot_stock_pool_symbols 列表序列化為 JSON 字串
        snapshot_json = json.dumps(monitor_config.snapshot_stock_pool_symbols) if monitor_config.snapshot_stock_pool_symbols else None
        
        return MonitorConfigsSchema(
            monitor_config_id=monitor_config.monitor_config_id,
            user_id=monitor_config.user_id,
            strategy_id=monitor_config.strategy_id,
            symbols=symbols_json,
            stock_pool_id=monitor_config.stock_pool_id,
            snapshot_stock_pool_symbols=snapshot_json,
            execution_frequency=str(monitor_config.execution_frequency)
        )
    
    def _schema_to_entity(self, config_schema: MonitorConfigsSchema) -> MonitorConfigEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            config_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 將 JSON 字串反序列化為 symbols 列表
        symbols_list = json.loads(config_schema.symbols) if config_schema.symbols else []
        
        # 將 JSON 字串反序列化為 snapshot_stock_pool_symbols 列表
        snapshot_list = json.loads(config_schema.snapshot_stock_pool_symbols) if config_schema.snapshot_stock_pool_symbols else []
        
        # 建立 ExecutionFrequency 值物件
        execution_frequency = ExecutionFrequency.create(config_schema.execution_frequency)
        
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return MonitorConfigEntity(
            monitor_config_id=config_schema.monitor_config_id,
            user_id=config_schema.user_id,
            strategy_id=config_schema.strategy_id,
            symbols=symbols_list,
            stock_pool_id=config_schema.stock_pool_id,
            snapshot_stock_pool_symbols=snapshot_list,
            execution_frequency=execution_frequency
        )
    
    def _update_schema_from_entity(self, config_schema: MonitorConfigsSchema, monitor_config: MonitorConfigEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            config_schema: ORM Schema
            monitor_config: Domain 實體
        """
        # 將 symbols 列表序列化為 JSON 字串
        symbols_json = json.dumps(monitor_config.symbols) if monitor_config.symbols else None
        
        # 將 snapshot_stock_pool_symbols 列表序列化為 JSON 字串
        snapshot_json = json.dumps(monitor_config.snapshot_stock_pool_symbols) if monitor_config.snapshot_stock_pool_symbols else None
        
        config_schema.user_id = monitor_config.user_id
        config_schema.strategy_id = monitor_config.strategy_id
        config_schema.symbols = symbols_json
        config_schema.stock_pool_id = monitor_config.stock_pool_id
        config_schema.snapshot_stock_pool_symbols = snapshot_json
        config_schema.execution_frequency = str(monitor_config.execution_frequency)


