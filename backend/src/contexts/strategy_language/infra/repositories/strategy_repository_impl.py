"""
strategy_repository_impl.py - Strategy Repository 實作
使用 SQLAlchemy 實作 StrategyRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.strategies import Strategies as StrategiesSchema
from src.contexts.strategy_language.domain.entities.strategy import Strategy as StrategyEntity
from src.contexts.strategy_language.domain.repositories.strategy_repository import StrategyRepository
from src.core.logger.logger import logger


class SqlStrategyRepository(BaseRepository[StrategiesSchema], StrategyRepository):
    """
    Strategy Repository 實作
    
    繼承 BaseRepository 和實作 StrategyRepository 介面
    負責 Strategy 實體的資料存取
    """
    
    def __init__(self):
        """初始化 Strategy Repository"""
        super().__init__(StrategiesSchema)
    
    def save(self, strategy: StrategyEntity) -> StrategyEntity:
        """
        儲存策略
        
        Args:
            strategy: 要儲存的策略實體
            
        Returns:
            儲存後的策略實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 id 為 0 或 None，表示新實體，需要插入
                if strategy.id == 0 or strategy.id is None:
                    strategy_schema = self._entity_to_schema(strategy)
                    # 設置 id 為 None，讓資料庫自動生成
                    strategy_schema.id = None
                    session.add(strategy_schema)
                    session.flush()
                    # 更新實體的 id 為資料庫生成的值
                    strategy.id = strategy_schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={strategy.id}")
                else:
                    # 嘗試查詢現有策略
                    strategy_schema = session.query(StrategiesSchema).filter_by(id=strategy.id).first()
                    
                    if strategy_schema:
                        # 更新現有策略
                        self._update_schema_from_entity(strategy_schema, strategy)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={strategy.id}")
                    else:
                        # 如果不存在但 id 不為 0，則插入（可能是在其他 session 中創建的）
                        strategy_schema = self._entity_to_schema(strategy)
                        session.add(strategy_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={strategy.id}")
                
                return strategy
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={strategy.id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, strategy_id: int) -> Optional[StrategyEntity]:
        """
        根據 ID 查詢策略
        
        Args:
            strategy_id: 策略 ID（整數）
            
        Returns:
            策略實體，如果不存在則返回 None
        """
        with get_session() as session:
            strategy_schema = session.query(StrategiesSchema).filter_by(id=strategy_id, deleted_at=None).first()
            
            if strategy_schema:
                logger.db_info(f"Fetch by id={strategy_id} table={self.table_name} result=found")
                return self._schema_to_entity(strategy_schema)
            else:
                logger.db_info(f"Fetch by id={strategy_id} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[StrategyEntity]:
        """
        查詢所有策略
        
        Returns:
            所有策略實體列表
        """
        with get_session() as session:
            strategy_schemas = session.query(StrategiesSchema).filter_by(deleted_at=None).all()
            strategies = [self._schema_to_entity(schema) for schema in strategy_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(strategies)}")
            return strategies
    
    def soft_delete(self, strategy_id: int) -> bool:
        """
        軟刪除策略
        """
        from datetime import datetime
        with get_session() as session:
            try:
                strategy_schema = session.query(StrategiesSchema).filter_by(id=strategy_id).first()
                
                if strategy_schema:
                    strategy_schema.deleted_at = datetime.utcnow()
                    session.flush()
                    logger.db_info(f"Soft delete success table={self.table_name} id={strategy_id}")
                    return True
                else:
                    logger.db_info(f"Soft delete failed table={self.table_name} id={strategy_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Soft delete failed table={self.table_name} id={strategy_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, strategy: StrategyEntity) -> StrategiesSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            strategy: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StrategiesSchema(
            id=strategy.id,
            name=strategy.name,
            buy_condition_group_id=strategy.buy_condition_group_id,
            sell_condition_group_id=strategy.sell_condition_group_id,
            updated_at=strategy.updated_at,
            deleted_at=strategy.deleted_at,
        )
    
    def _schema_to_entity(self, strategy_schema: StrategiesSchema) -> StrategyEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            strategy_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        return StrategyEntity(
            id=strategy_schema.id,
            name=strategy_schema.name,
            group_id=0,
            buy_condition_group_id=strategy_schema.buy_condition_group_id,
            sell_condition_group_id=strategy_schema.sell_condition_group_id,
            updated_at=strategy_schema.updated_at,
            deleted_at=strategy_schema.deleted_at,
        )
    
    def _update_schema_from_entity(self, strategy_schema: StrategiesSchema, strategy: StrategyEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            strategy_schema: ORM Schema
            strategy: Domain 實體
        """
        strategy_schema.name = strategy.name
        strategy_schema.buy_condition_group_id = strategy.buy_condition_group_id
        strategy_schema.sell_condition_group_id = strategy.sell_condition_group_id
        strategy_schema.updated_at = strategy.updated_at
        strategy_schema.deleted_at = strategy.deleted_at





