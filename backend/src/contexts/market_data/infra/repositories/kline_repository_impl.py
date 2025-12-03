"""
kline_repository_impl.py - Kline Repository 實作
使用 SQLAlchemy 實作 KlineRepository 介面
"""

from typing import Optional, List
from datetime import date
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, desc

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.market_data.infra.schema.kline_daily import KlineDaily as KlineDailySchema
from src.contexts.market_data.domain.entities.kline_daily import KlineDaily as KlineDailyEntity
from src.contexts.market_data.domain.repositories.kline_repository import KlineRepository
from src.core.logger.logger import logger


class SqlKlineRepository(BaseRepository[KlineDailySchema], KlineRepository):
    """
    Kline Repository 實作
    
    繼承 BaseRepository 和實作 KlineRepository 介面
    負責 KlineDaily 實體的資料存取
    注意：kline_daily 表使用複合主鍵 (symbol, date)，沒有單獨的 id
    """
    
    def __init__(self):
        """初始化 Kline Repository"""
        super().__init__(KlineDailySchema)
    
    def save(self, kline: KlineDailyEntity) -> KlineDailyEntity:
        """
        儲存 K 線資料
        
        Args:
            kline: 要儲存的 K 線實體
            
        Returns:
            儲存後的 K 線實體
        """
        with get_session() as session:
            try:
                kline_schema = session.query(KlineDailySchema).filter(
                    and_(
                        KlineDailySchema.symbol == kline.symbol,
                        KlineDailySchema.date == kline.date
                    )
                ).first()
                
                if kline_schema:
                    # 更新現有 K 線
                    self._update_schema_from_entity(kline_schema, kline)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={kline.symbol} date={kline.date}")
                else:
                    # 新增 K 線
                    kline_schema = self._entity_to_schema(kline)
                    session.add(kline_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={kline.symbol} date={kline.date}")
                
                return kline
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={kline.symbol} date={kline.date} error={type(e).__name__}")
                raise
    
    def save_batch(self, klines: List[KlineDailyEntity]) -> List[KlineDailyEntity]:
        """
        批次儲存 K 線資料
        
        Args:
            klines: 要儲存的 K 線實體列表
            
        Returns:
            儲存後的 K 線實體列表
        """
        with get_session() as session:
            try:
                saved_klines = []
                for kline in klines:
                    kline_schema = session.query(KlineDailySchema).filter(
                        and_(
                            KlineDailySchema.symbol == kline.symbol,
                            KlineDailySchema.date == kline.date
                        )
                    ).first()
                    
                    if kline_schema:
                        self._update_schema_from_entity(kline_schema, kline)
                    else:
                        kline_schema = self._entity_to_schema(kline)
                        session.add(kline_schema)
                    
                    saved_klines.append(kline)
                
                session.flush()
                logger.db_info(f"Batch save success table={self.table_name} count={len(klines)}")
                return saved_klines
                
            except IntegrityError as e:
                logger.db_error(f"Batch save failed table={self.table_name} count={len(klines)} error={type(e).__name__}")
                raise
    
    def find_by_id(self, kline_id: int) -> Optional[KlineDailyEntity]:
        """
        根據 ID 查詢 K 線資料
        
        注意：kline_daily 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 None
        
        Args:
            kline_id: K 線 ID（不適用，因為使用複合主鍵）
            
        Returns:
            None（因為使用複合主鍵）
        """
        logger.db_info(f"Find by id not supported for kline_daily table (composite primary key)")
        return None
    
    def find_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> Optional[KlineDailyEntity]:
        """
        根據股票代碼和日期查詢 K 線資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            找到的 K 線實體，如果不存在則回傳 None
        """
        with get_session() as session:
            kline_schema = session.query(KlineDailySchema).filter(
                and_(
                    KlineDailySchema.symbol == symbol.upper(),
                    KlineDailySchema.date == date
                )
            ).first()
            
            if kline_schema:
                logger.db_info(f"Fetch by symbol={symbol} date={date} table={self.table_name} result=found")
                return self._schema_to_entity(kline_schema)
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
    ) -> List[KlineDailyEntity]:
        """
        根據股票代碼查詢 K 線資料
        
        Args:
            symbol: 股票代碼
            start_date: 開始日期（包含）
            end_date: 結束日期（包含）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            K 線實體列表（按日期升序排列）
        """
        with get_session() as session:
            query = session.query(KlineDailySchema).filter(
                KlineDailySchema.symbol == symbol.upper()
            )
            
            if start_date:
                query = query.filter(KlineDailySchema.date >= start_date)
            if end_date:
                query = query.filter(KlineDailySchema.date <= end_date)
            
            query = query.order_by(KlineDailySchema.date.asc())
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            kline_schemas = query.all()
            klines = [self._schema_to_entity(schema) for schema in kline_schemas]
            
            logger.db_info(f"Query by symbol={symbol} table={self.table_name} count={len(klines)}")
            return klines
    
    def find_latest_by_symbol(
        self,
        symbol: str,
        limit: int = 1
    ) -> List[KlineDailyEntity]:
        """
        查詢指定股票的最新 K 線資料
        
        Args:
            symbol: 股票代碼
            limit: 限制筆數（預設為 1）
            
        Returns:
            最新的 K 線實體列表（按日期降序排列）
        """
        with get_session() as session:
            query = session.query(KlineDailySchema).filter(
                KlineDailySchema.symbol == symbol.upper()
            ).order_by(desc(KlineDailySchema.date)).limit(limit)
            
            kline_schemas = query.all()
            klines = [self._schema_to_entity(schema) for schema in kline_schemas]
            
            logger.db_info(f"Query latest by symbol={symbol} table={self.table_name} count={len(klines)}")
            return klines
    
    def exists_by_symbol_and_date(
        self,
        symbol: str,
        date: date
    ) -> bool:
        """
        檢查指定股票和日期的 K 線資料是否存在
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否存在
        """
        with get_session() as session:
            exists = session.query(KlineDailySchema).filter(
                and_(
                    KlineDailySchema.symbol == symbol.upper(),
                    KlineDailySchema.date == date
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
        刪除指定股票和日期的 K 線資料
        
        Args:
            symbol: 股票代碼
            date: 日期
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            kline_schema = session.query(KlineDailySchema).filter(
                and_(
                    KlineDailySchema.symbol == symbol.upper(),
                    KlineDailySchema.date == date
                )
            ).first()
            
            if kline_schema:
                session.delete(kline_schema)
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
        刪除指定股票的所有 K 線資料
        
        Args:
            symbol: 股票代碼
            
        Returns:
            刪除的筆數
        """
        with get_session() as session:
            deleted_count = session.query(KlineDailySchema).filter(
                KlineDailySchema.symbol == symbol.upper()
            ).delete()
            session.flush()
            
            logger.db_info(f"Delete by symbol success table={self.table_name} symbol={symbol} count={deleted_count}")
            return deleted_count
    
    def _entity_to_schema(self, kline: KlineDailyEntity) -> KlineDailySchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            kline: Domain 實體
            
        Returns:
            ORM Schema
        """
        return KlineDailySchema(
            symbol=kline.symbol,
            date=kline.date,
            open=kline.open,
            high=kline.high,
            low=kline.low,
            close=kline.close,
            volume=kline.volume
        )
    
    def _schema_to_entity(self, kline_schema: KlineDailySchema) -> KlineDailyEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            kline_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        return KlineDailyEntity(
            id=0,  # kline_daily 表沒有 id 欄位
            symbol=kline_schema.symbol,
            date=kline_schema.date,
            open=kline_schema.open,
            high=kline_schema.high,
            low=kline_schema.low,
            close=kline_schema.close,
            volume=kline_schema.volume
        )
    
    def _update_schema_from_entity(self, kline_schema: KlineDailySchema, kline: KlineDailyEntity):
        """
        從 Domain 實體更新 ORM Schema
        
        Args:
            kline_schema: 要更新的 ORM Schema
            kline: Domain 實體
        """
        kline_schema.open = kline.open
        kline_schema.high = kline.high
        kline_schema.low = kline.low
        kline_schema.close = kline.close
        kline_schema.volume = kline.volume




