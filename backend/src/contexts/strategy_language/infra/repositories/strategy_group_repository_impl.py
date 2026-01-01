"""
strategy_group_repository_impl.py - StrategyGroup Repository 實作
使用 SQLAlchemy 實作 StrategyGroupRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.strategy_language.infra.schema.strategy_groups import StrategyGroups as StrategyGroupsSchema
from src.contexts.strategy_language.domain.entities.strategy_group import StrategyGroup as StrategyGroupEntity
from src.contexts.strategy_language.domain.repositories.strategy_group_repository import StrategyGroupRepository
from src.core.logger.logger import logger


class SqlStrategyGroupRepository(BaseRepository[StrategyGroupsSchema], StrategyGroupRepository):
    """
    StrategyGroup Repository 實作
    
    繼承 BaseRepository 和實作 StrategyGroupRepository 介面
    負責 StrategyGroup 實體的資料存取
    """
    
    def __init__(self):
        """初始化 StrategyGroup Repository"""
        super().__init__(StrategyGroupsSchema)
    
    def save(self, group: StrategyGroupEntity) -> StrategyGroupEntity:
        """
        儲存策略群組
        
        Args:
            group: 要儲存的策略群組實體
            
        Returns:
            儲存後的策略群組實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 id 為 0 或 None，表示新實體，需要插入
                if group.id == 0 or group.id is None:
                    group_schema = self._entity_to_schema(group)
                    # 設置 id 為 None，讓資料庫自動生成
                    group_schema.id = None
                    session.add(group_schema)
                    session.flush()
                    # 更新實體的 id 為資料庫生成的值
                    group.id = group_schema.id
                    logger.db_info(f"Insert success table={self.table_name} id={group.id}")
                else:
                    # 嘗試查詢現有群組
                    group_schema = session.query(StrategyGroupsSchema).filter_by(id=group.id).first()
                    
                    if group_schema:
                        # 更新現有群組
                        self._update_schema_from_entity(group_schema, group)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} id={group.id}")
                    else:
                        # 如果不存在但 id 不為 0，則插入（可能是在其他 session 中創建的）
                        group_schema = self._entity_to_schema(group)
                        session.add(group_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} id={group.id}")
                
                return group
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} id={group.id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, group_id: int) -> Optional[StrategyGroupEntity]:
        """
        根據 ID 查詢策略群組
        
        Args:
            group_id: 群組 ID（整數）
            
        Returns:
            策略群組實體，如果不存在則返回 None
        """
        with get_session() as session:
            group_schema = session.query(StrategyGroupsSchema).filter_by(id=group_id).first()
            
            if group_schema:
                logger.db_info(f"Fetch by id={group_id} table={self.table_name} result=found")
                return self._schema_to_entity(group_schema)
            else:
                logger.db_info(f"Fetch by id={group_id} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[StrategyGroupEntity]:
        """
        查詢所有策略群組
        
        Returns:
            所有策略群組實體列表
        """
        with get_session() as session:
            group_schemas = session.query(StrategyGroupsSchema).all()
            groups = [self._schema_to_entity(schema) for schema in group_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(groups)}")
            return groups
    
    def delete(self, group_id: int) -> bool:
        """
        刪除策略群組
        
        Args:
            group_id: 群組 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                group_schema = session.query(StrategyGroupsSchema).filter_by(id=group_id).first()
                
                if group_schema:
                    session.delete(group_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} id={group_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} id={group_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} id={group_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, group: StrategyGroupEntity) -> StrategyGroupsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            group: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StrategyGroupsSchema(
            id=group.id,
            name=group.name,
            description=group.description
        )
    
    def _schema_to_entity(self, group_schema: StrategyGroupsSchema) -> StrategyGroupEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            group_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        return StrategyGroupEntity(
            id=group_schema.id,
            name=group_schema.name,
            description=group_schema.description
        )
    
    def _update_schema_from_entity(self, group_schema: StrategyGroupsSchema, group: StrategyGroupEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            group_schema: ORM Schema
            group: Domain 實體
        """
        group_schema.name = group.name
        group_schema.description = group.description





