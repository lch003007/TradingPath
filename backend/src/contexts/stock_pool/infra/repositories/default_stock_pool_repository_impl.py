"""
default_stock_pool_repository_impl.py - DefaultStockPool Repository 實作
使用 SQLAlchemy 實作 DefaultStockPoolRepository 介面
"""

import json
from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.stock_pool.infra.schema.default_stock_pools import DefaultStockPools as DefaultStockPoolsSchema
from src.contexts.stock_pool.domain.entities.default_stock_pool import DefaultStockPool as DefaultStockPoolEntity
from src.contexts.stock_pool.domain.repositories.default_stock_pool_repository import DefaultStockPoolRepository
from src.core.logger.logger import logger


class SqlDefaultStockPoolRepository(BaseRepository[DefaultStockPoolsSchema], DefaultStockPoolRepository):
    """
    DefaultStockPool Repository 實作
    
    繼承 BaseRepository 和實作 DefaultStockPoolRepository 介面
    負責 DefaultStockPool 實體的資料存取
    """
    
    def __init__(self):
        """初始化 DefaultStockPool Repository"""
        super().__init__(DefaultStockPoolsSchema)
    
    def save(self, stock_pool: DefaultStockPoolEntity) -> DefaultStockPoolEntity:
        """
        儲存預設股票池
        
        Args:
            stock_pool: 要儲存的預設股票池實體
            
        Returns:
            儲存後的預設股票池實體（包含自動生成的 id）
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
                    pool_schema = session.query(DefaultStockPoolsSchema).filter_by(pool_id=stock_pool.pool_id).first()
                    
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
    
    def find_by_id(self, pool_id: int) -> Optional[DefaultStockPoolEntity]:
        """
        根據 ID 查詢預設股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            預設股票池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(DefaultStockPoolsSchema).filter_by(pool_id=pool_id).first()
            
            if pool_schema:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Fetch by pool_id={pool_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_name(self, name: str) -> Optional[DefaultStockPoolEntity]:
        """
        根據名稱查詢預設股票池
        
        Args:
            name: 股票池名稱
            
        Returns:
            預設股票池實體，如果不存在則返回 None
        """
        with get_session() as session:
            pool_schema = session.query(DefaultStockPoolsSchema).filter_by(name=name).first()
            
            if pool_schema:
                logger.db_info(f"Fetch by name={name} table={self.table_name} result=found")
                return self._schema_to_entity(pool_schema)
            else:
                logger.db_info(f"Fetch by name={name} table={self.table_name} result=not_found")
                return None
    
    def find_all(self) -> List[DefaultStockPoolEntity]:
        """
        查詢所有預設股票池
        
        Returns:
            所有預設股票池實體列表
        """
        with get_session() as session:
            pool_schemas = session.query(DefaultStockPoolsSchema).all()
            pools = [self._schema_to_entity(schema) for schema in pool_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(pools)}")
            return pools
    
    def delete(self, pool_id: int) -> bool:
        """
        刪除預設股票池
        
        Args:
            pool_id: 股票池 ID（整數）
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                pool_schema = session.query(DefaultStockPoolsSchema).filter_by(pool_id=pool_id).first()
                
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
    
    def _entity_to_schema(self, stock_pool: DefaultStockPoolEntity) -> DefaultStockPoolsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            stock_pool: Domain 實體
            
        Returns:
            ORM Schema
        """
        return DefaultStockPoolsSchema(
            pool_id=stock_pool.pool_id,
            name=stock_pool.name,
            symbols=json.dumps(stock_pool.symbols)  # 將 List[str] 轉換為 JSON 字串
        )
    
    def _schema_to_entity(self, pool_schema: DefaultStockPoolsSchema) -> DefaultStockPoolEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            pool_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 將 JSON 字串轉換為 List[str]
        symbols = json.loads(pool_schema.symbols) if pool_schema.symbols else []
        
        return DefaultStockPoolEntity(
            pool_id=pool_schema.pool_id,
            name=pool_schema.name,
            symbols=symbols
        )
    
    def _update_schema_from_entity(self, pool_schema: DefaultStockPoolsSchema, stock_pool: DefaultStockPoolEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            pool_schema: ORM Schema
            stock_pool: Domain 實體
        """
        pool_schema.name = stock_pool.name
        pool_schema.symbols = json.dumps(stock_pool.symbols)  # 將 List[str] 轉換為 JSON 字串


