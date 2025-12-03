"""
sql_user_capital_pool_repository.py - UserCapitalPool Repository 實作
使用 SQLAlchemy 實作 UserCapitalPoolRepository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.user_portfolio.infra.schema.user_capital_pools import UserCapitalPools as UserCapitalPoolsSchema
from src.contexts.user_portfolio.domain.entities.user_capital_pool import UserCapitalPool as UserCapitalPoolEntity
from src.contexts.user_portfolio.domain.repositories.user_capital_pool_repository import UserCapitalPoolRepository
from src.core.logger.logger import logger


class SqlUserCapitalPoolRepository(BaseRepository[UserCapitalPoolsSchema], UserCapitalPoolRepository):
    """
    UserCapitalPool Repository 實作
    
    繼承 BaseRepository 和實作 UserCapitalPoolRepository 介面
    負責 UserCapitalPool 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 UserCapitalPool Repository"""
        super().__init__(UserCapitalPoolsSchema)
    
    def find_by_id(self, pool_id: str) -> Optional[UserCapitalPoolEntity]:
        """
        根據資金池 ID 查詢使用者資金池
        
        Args:
            pool_id: 資金池 ID
            
        Returns:
            使用者資金池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(UserCapitalPoolsSchema).filter_by(pool_id=pool_id).first()
            
            if pool_schema:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(self, user_id: str) -> Optional[UserCapitalPoolEntity]:
        """
        根據使用者 ID 查詢使用者資金池
        
        Args:
            user_id: 使用者 ID
            
        Returns:
            使用者資金池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(UserCapitalPoolsSchema).filter_by(user_id=user_id).first()
            
            if pool_schema:
                logger.db_info(f"Query by user_id={user_id} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Query by user_id={user_id} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[UserCapitalPoolEntity]:
        """
        查詢所有使用者資金池
        
        Returns:
            所有使用者資金池實體列表
        """
        with get_session() as session:
            pool_schemas = session.query(UserCapitalPoolsSchema).all()
            pools = [self._schema_to_entity(schema) for schema in pool_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(pools)}")
            return pools
    
    def save(self, capital_pool: UserCapitalPoolEntity) -> UserCapitalPoolEntity:
        """
        儲存使用者資金池（新增或更新）
        
        Args:
            capital_pool: 要儲存的使用者資金池實體
            
        Returns:
            儲存後的使用者資金池實體
        """
        with get_session() as session:
            try:
                pool_schema = session.query(UserCapitalPoolsSchema).filter_by(pool_id=capital_pool.pool_id).first()
                
                if pool_schema:
                    # 更新現有資金池
                    self._update_schema_from_entity(pool_schema, capital_pool)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} pool_id={capital_pool.pool_id}")
                else:
                    # 新增資金池
                    pool_schema = self._entity_to_schema(capital_pool)
                    session.add(pool_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} pool_id={capital_pool.pool_id}")
                
                return capital_pool
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} pool_id={capital_pool.pool_id} error={type(e).__name__}")
                raise
    
    def delete(self, pool_id: str) -> bool:
        """
        刪除使用者資金池
        
        Args:
            pool_id: 資金池 ID
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                pool_schema = session.query(UserCapitalPoolsSchema).filter_by(pool_id=pool_id).first()
                
                if pool_schema:
                    session.delete(pool_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} pool_id={pool_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} pool_id={pool_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} pool_id={pool_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, capital_pool: UserCapitalPoolEntity) -> UserCapitalPoolsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            capital_pool: Domain 實體
            
        Returns:
            ORM Schema
        """
        return UserCapitalPoolsSchema(
            pool_id=capital_pool.pool_id,
            user_id=capital_pool.user_id,
            total_capital=capital_pool.total_capital,
            available_capital=capital_pool.available_capital,
            used_capital=capital_pool.used_capital,
            updated_at=capital_pool.updated_at
        )
    
    def _schema_to_entity(self, pool_schema: UserCapitalPoolsSchema) -> UserCapitalPoolEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            pool_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 使用 create 方法建立實體，但需要手動設置所有欄位
        # 因為 create 方法會驗證並初始化，這裡我們直接建立實體
        capital_pool = UserCapitalPoolEntity(
            pool_id=pool_schema.pool_id,
            user_id=pool_schema.user_id,
            total_capital=pool_schema.total_capital,
            available_capital=pool_schema.available_capital,
            used_capital=pool_schema.used_capital,
            updated_at=pool_schema.updated_at
        )
        
        return capital_pool
    
    def _update_schema_from_entity(self, pool_schema: UserCapitalPoolsSchema, capital_pool: UserCapitalPoolEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            pool_schema: ORM Schema
            capital_pool: Domain 實體
        """
        pool_schema.user_id = capital_pool.user_id
        pool_schema.total_capital = capital_pool.total_capital
        pool_schema.available_capital = capital_pool.available_capital
        pool_schema.used_capital = capital_pool.used_capital
        pool_schema.updated_at = capital_pool.updated_at


