"""
fundamental_repository_impl.py - Fundamental Repository 實作
使用 SQLAlchemy 實作 FundamentalRepository 介面
"""

from typing import Optional, List
from datetime import date
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, desc

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.market_data.infra.schema.fundamentals import Fundamentals as FundamentalsSchema
from src.contexts.market_data.domain.entities.fundamental_record import FundamentalRecord as FundamentalRecordEntity
from src.contexts.market_data.domain.repositories.fundamental_repository import FundamentalRepository
from src.core.logger.logger import logger


class SqlFundamentalRepository(BaseRepository[FundamentalsSchema], FundamentalRepository):
    """
    Fundamental Repository 實作
    
    繼承 BaseRepository 和實作 FundamentalRepository 介面
    負責 FundamentalRecord 實體的資料存取
    注意：fundamentals 表使用複合主鍵 (symbol, date)，沒有單獨的 id
    """
    
    def __init__(self):
        """初始化 Fundamental Repository"""
        super().__init__(FundamentalsSchema)
    
    def save(self, fundamental: FundamentalRecordEntity) -> FundamentalRecordEntity:
        """
        儲存基本面資料
        
        Args:
            fundamental: 要儲存的基本面實體
            
        Returns:
            儲存後的基本面實體
        """
        with get_session() as session:
            try:
                fundamental_schema = session.query(FundamentalsSchema).filter(
                    and_(
                        FundamentalsSchema.symbol == fundamental.symbol,
                        FundamentalsSchema.date == fundamental.date
                    )
                ).first()
                
                if fundamental_schema:
                    # 更新現有基本面
                    self._update_schema_from_entity(fundamental_schema, fundamental)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={fundamental.symbol} date={fundamental.date}")
                else:
                    # 新增基本面
                    fundamental_schema = self._entity_to_schema(fundamental)
                    session.add(fundamental_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={fundamental.symbol} date={fundamental.date}")
                
                return fundamental
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={fundamental.symbol} date={fundamental.date} error={type(e).__name__}")
                raise
    
    def save_batch(self, fundamentals: List[FundamentalRecordEntity]) -> List[FundamentalRecordEntity]:
        """
        批次儲存基本面資料
        
        Args:
            fundamentals: 要儲存的基本面實體列表
            
        Returns:
            儲存後的基本面實體列表
        """
        with get_session() as session:
            try:
                saved_fundamentals = []
                for fundamental in fundamentals:
                    fundamental_schema = session.query(FundamentalsSchema).filter(
                        and_(
                            FundamentalsSchema.symbol == fundamental.symbol,
                            FundamentalsSchema.date == fundamental.date
                        )
                    ).first()
                    
                    if fundamental_schema:
                        self._update_schema_from_entity(fundamental_schema, fundamental)
                    else:
                        fundamental_schema = self._entity_to_schema(fundamental)
                        session.add(fundamental_schema)
                    
                    saved_fundamentals.append(fundamental)
                
                session.flush()
                logger.db_info(f"Batch save success table={self.table_name} count={len(fundamentals)}")
                return saved_fundamentals
                
            except IntegrityError as e:
                logger.db_error(f"Batch save failed table={self.table_name} count={len(fundamentals)} error={type(e).__name__}")
                raise
    
    def find_by_id(self, fundamental_id: int) -> Optional[FundamentalRecordEntity]:
        """
        根據 ID 查詢基本面資料
        
        注意：fundamentals 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 None
        
        Args:
            fundamental_id: 基本面 ID（不適用，因為使用複合主鍵）
            
        Returns:
            None（因為使用複合主鍵）
        """
        logger.db_info(f"Find by id not supported for fundamentals table (composite primary key)")
        return None
    
    def find_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> Optional[FundamentalRecordEntity]:
        """
        根據股票代碼和日期查詢基本面資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            找到的基本面實體，如果不存在則回傳 None
        """
        with get_session() as session:
            fundamental_schema = session.query(FundamentalsSchema).filter(
                and_(
                    FundamentalsSchema.symbol == symbol.upper(),
                    FundamentalsSchema.date == date
                )
            ).first()
            
            if fundamental_schema:
                logger.db_info(f"Fetch by symbol={symbol} date={date} table={self.table_name} result=found")
                return self._schema_to_entity(fundamental_schema)
            else:
                logger.db_info(f"Fetch by symbol={symbol} date={date} table={self.table_name} result=not_found")
                return None
    
    def find_by_symbol(
        self,
        symbol: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[FundamentalRecordEntity]:
        """
        根據股票代碼查詢基本面資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            基本面實體列表（按日期升序排列）
        """
        with get_session() as session:
            query = session.query(FundamentalsSchema).filter(
                FundamentalsSchema.symbol == symbol.upper()
            )
            
            if start_date:
                query = query.filter(FundamentalsSchema.date >= start_date)
            if end_date:
                query = query.filter(FundamentalsSchema.date <= end_date)
            
            query = query.order_by(FundamentalsSchema.date.asc())
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            fundamental_schemas = query.all()
            fundamentals = [self._schema_to_entity(schema) for schema in fundamental_schemas]
            
            logger.db_info(f"Query by symbol={symbol} table={self.table_name} count={len(fundamentals)}")
            return fundamentals
    
    def find_latest_by_symbol(
        self,
        symbol: str,
        limit: int = 1
    ) -> List[FundamentalRecordEntity]:
        """
        查詢指定股票的最新基本面資料
        
        Args:
            symbol: 股票代碼
            limit: 限制筆數（預設為 1）
            
        Returns:
            最新的基本面實體列表（按日期降序排列）
        """
        with get_session() as session:
            query = session.query(FundamentalsSchema).filter(
                FundamentalsSchema.symbol == symbol.upper()
            ).order_by(desc(FundamentalsSchema.date)).limit(limit)
            
            fundamental_schemas = query.all()
            fundamentals = [self._schema_to_entity(schema) for schema in fundamental_schemas]
            
            logger.db_info(f"Query latest by symbol={symbol} table={self.table_name} count={len(fundamentals)}")
            return fundamentals
    
    def exists_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        檢查指定股票和日期的基本面資料是否存在
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否存在
        """
        with get_session() as session:
            exists = session.query(FundamentalsSchema).filter(
                and_(
                    FundamentalsSchema.symbol == symbol.upper(),
                    FundamentalsSchema.date == date
                )
            ).first() is not None
            logger.db_info(f"Check exists symbol={symbol} date={date} table={self.table_name} result={exists}")
            return exists
    
    def delete_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        刪除指定股票和日期的基本面資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            fundamental_schema = session.query(FundamentalsSchema).filter(
                and_(
                    FundamentalsSchema.symbol == symbol.upper(),
                    FundamentalsSchema.date == date
                )
            ).first()
            
            if fundamental_schema:
                session.delete(fundamental_schema)
                session.flush()
                logger.db_info(f"Delete success table={self.table_name} symbol={symbol} date={date}")
                return True
            else:
                logger.db_info(f"Delete failed table={self.table_name} symbol={symbol} date={date} reason=not_found")
                return False
    
    def delete_by_symbol(
        self,
        symbol: str
    ) -> int:
        """
        刪除指定股票的所有基本面資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            刪除的筆數
        """
        with get_session() as session:
            deleted_count = session.query(FundamentalsSchema).filter(
                FundamentalsSchema.symbol == symbol.upper()
            ).delete()
            session.flush()
            
            logger.db_info(f"Delete by symbol success table={self.table_name} symbol={symbol} count={deleted_count}")
            return deleted_count
    
    def _entity_to_schema(self, fundamental: FundamentalRecordEntity) -> FundamentalsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            fundamental: Domain 實體
            
        Returns:
            ORM Schema
        """
        return FundamentalsSchema(
            symbol=fundamental.symbol,
            date=fundamental.date,
            eps=fundamental.eps,
            roe=fundamental.roe,
            revenue=fundamental.revenue
        )
    
    def _schema_to_entity(self, fundamental_schema: FundamentalsSchema) -> FundamentalRecordEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            fundamental_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        return FundamentalRecordEntity(
            id=0,  # fundamentals 表沒有 id 欄位
            symbol=fundamental_schema.symbol,
            date=fundamental_schema.date,
            eps=fundamental_schema.eps,
            roe=fundamental_schema.roe,
            revenue=fundamental_schema.revenue
        )
    
    def _update_schema_from_entity(self, fundamental_schema: FundamentalsSchema, fundamental: FundamentalRecordEntity):
        """
        從 Domain 實體更新 ORM Schema
        
        Args:
            fundamental_schema: 要更新的 ORM Schema
            fundamental: Domain 實體
        """
        fundamental_schema.eps = fundamental.eps
        fundamental_schema.roe = fundamental.roe
        fundamental_schema.revenue = fundamental.revenue




