"""
user_stock_pool_repository_impl.py - UserStockPool Repository 實作
使用 SQLAlchemy 實作 UserStockPoolRepository 介面
"""

import json
from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.stock_pool.infra.schema.user_stock_pools import UserStockPools as UserStockPoolsSchema
from src.contexts.stock_pool.domain.entities.user_stock_pool import UserStockPool as UserStockPoolEntity
from src.contexts.stock_pool.domain.repositories.user_stock_pool_repository import UserStockPoolRepository
from src.core.logger.logger import logger


class SqlUserStockPoolRepository(BaseRepository[UserStockPoolsSchema], UserStockPoolRepository):
    """
    UserStockPool Repository 實作
    
    繼承 BaseRepository 和實作 UserStockPoolRepository 介面
    負責 UserStockPool 實體的資料存取
    """
    
    def __init__(self):
        """初始化 UserStockPool Repository"""
        super().__init__(UserStockPoolsSchema)
    
    def save(self, stock_pool: UserStockPoolEntity) -> UserStockPoolEntity:
        """
        儲存使用者股票池
        
        Args:
            stock_pool: 要儲存的使用者股票池實體
            
        Returns:
            儲存後的使用者股票池實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 pool_id 為 0 或 None，表示新實體，需要插入
                if stock_pool.pool_id == 0 or stock_pool.pool_id is None:
                    pool_schema = self._entity_to_schema(stock_pool)
                    # 設置 pool_id 為 None，讓資料庫自動生成
                    pool_schema.pool_id = None
                    session.add(pool_schema)
                    session.flush()
                    # 更新實體的 pool_id 為資料庫生成的值
                    stock_pool.pool_id = pool_schema.pool_id
                    logger.db_info(f"Insert success table={self.table_name} pool_id={stock_pool.pool_id}")
                else:
                    # 嘗試查詢現有股票池
                    pool_schema = session.query(UserStockPoolsSchema).filter_by(pool_id=stock_pool.pool_id).first()
                    
                    if pool_schema:
                        # 更新現有股票池
                        self._update_schema_from_entity(pool_schema, stock_pool)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} pool_id={stock_pool.pool_id}")
                    else:
                        # 如果不存在但 pool_id 不為 0，則插入（可能是在其他 session 中創建的）
                        pool_schema = self._entity_to_schema(stock_pool)
                        session.add(pool_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} pool_id={stock_pool.pool_id}")
                
                return stock_pool
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} pool_id={stock_pool.pool_id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, pool_id: int) -> Optional[UserStockPoolEntity]:
        """
        根據 ID 查詢使用者股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(UserStockPoolsSchema).filter_by(pool_id=pool_id).first()
            
            if pool_schema:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(self, user_id: int) -> List[UserStockPoolEntity]:
        """
        根據使用者 ID 查詢使用者股票池列表
        
        Args:
            user_id: 使用者 ID（整數）
            
        Returns:
            使用者股票池實體列表
        """
        with get_session() as session:
            pool_schemas = session.query(UserStockPoolsSchema).filter_by(user_id=user_id).all()
            pools = [self._schema_to_entity(schema) for schema in pool_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(pools)}")
            return pools
    
    def find_by_user_id_and_name(self, user_id: int, name: str) -> Optional[UserStockPoolEntity]:
        """
        根據使用者 ID 和名稱查詢使用者股票池
        
        Args:
            user_id: 使用者 ID（整數）
            name: 股票池名稱
            
        Returns:
            使用者股票池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(UserStockPoolsSchema).filter_by(
                user_id=user_id,
                name=name
            ).first()
            
            if pool_schema:
                logger.db_info(f"Fetch by user_id={user_id} name={name} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Fetch by user_id={user_id} name={name} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[UserStockPoolEntity]:
        """
        查詢所有使用者股票池
        
        Returns:
            所有使用者股票池實體列表
        """
        with get_session() as session:
            pool_schemas = session.query(UserStockPoolsSchema).all()
            pools = [self._schema_to_entity(schema) for schema in pool_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(pools)}")
            return pools
    
    def delete(self, pool_id: int) -> bool:
        """
        刪除使用者股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                pool_schema = session.query(UserStockPoolsSchema).filter_by(pool_id=pool_id).first()
                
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
    
    def _entity_to_schema(self, stock_pool: UserStockPoolEntity) -> UserStockPoolsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            stock_pool: Domain 實體
            
        Returns:
            ORM Schema
        """
        return UserStockPoolsSchema(
            pool_id=stock_pool.pool_id,
            user_id=stock_pool.user_id,
            name=stock_pool.name,
            symbols=json.dumps(stock_pool.symbols),  # 將 List[str] 轉換為 JSON 字串
            updated_at=stock_pool.updated_at
        )
    
    def _schema_to_entity(self, pool_schema: UserStockPoolsSchema) -> UserStockPoolEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            pool_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 將 JSON 字串轉換為 List[str]
        symbols = json.loads(pool_schema.symbols) if pool_schema.symbols else []
        
        return UserStockPoolEntity(
            pool_id=pool_schema.pool_id,
            user_id=pool_schema.user_id,
            name=pool_schema.name,
            symbols=symbols,
            updated_at=pool_schema.updated_at
        )
    
    def _update_schema_from_entity(self, pool_schema: UserStockPoolsSchema, stock_pool: UserStockPoolEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            pool_schema: ORM Schema
            stock_pool: Domain 實體
        """
        pool_schema.user_id = stock_pool.user_id
        pool_schema.name = stock_pool.name
        pool_schema.symbols = json.dumps(stock_pool.symbols)  # 將 List[str] 轉換為 JSON 字串
        pool_schema.updated_at = stock_pool.updated_at


