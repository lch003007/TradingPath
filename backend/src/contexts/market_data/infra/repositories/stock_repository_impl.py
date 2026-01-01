"""
stock_repository_impl.py - Stock Repository 實作
使用 SQLAlchemy 實作 Stock Repository 介面
"""

from typing import Optional, List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.market_data.infra.schema.stocks import Stocks as StocksSchema
from src.contexts.market_data.domain.entities.stock import Stock as StockEntity
from src.contexts.market_data.domain.repositories.stock_repository import StockRepository
from src.core.logger.logger import logger


class SqlStockRepository(BaseRepository[StocksSchema], StockRepository):
    """
    Stock Repository 實作
    
    繼承 BaseRepository 和實作 StockRepository 介面
    負責 Stock 實體的資料存取
    注意：stocks 表的主鍵是 symbol，不是 id
    """
    
    def __init__(self):
        """初始化 Stock Repository"""
        super().__init__(StocksSchema)
    
    def save(self, stock: StockEntity) -> StockEntity:
        """
        儲存股票
        
        Args:
            stock: 要儲存的股票實體
            
        Returns:
            儲存後的股票實體
        """
        with get_session() as session:
            try:
                stock_schema = session.query(StocksSchema).filter_by(symbol=stock.symbol).first()
                
                if stock_schema:
                    # 更新現有股票
                    self._update_schema_from_entity(stock_schema, stock)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={stock.symbol}")
                else:
                    # 新增股票
                    stock_schema = self._entity_to_schema(stock)
                    session.add(stock_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={stock.symbol}")
                
                return stock
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={stock.symbol} error={type(e).__name__}")
                raise
    
    def find_by_id(self, stock_id: int) -> Optional[StockEntity]:
        """
        根據 ID 查詢股票
        
        注意：stocks 表的主鍵是 symbol，此方法不適用
        此方法保留以符合介面，但會回傳 None
        
        Args:
            stock_id: 股票 ID（不適用，因為主鍵是 symbol）
            
        Returns:
            None（因為主鍵是 symbol）
        """
        logger.db_info(f"Find by id not supported for stocks table (primary key is symbol)")
        return None
    
    def find_by_symbol(self, symbol: str) -> Optional[StockEntity]:
        """
        根據股票代碼查詢股票
        
        Args:
            symbol: 股票代碼
            
        Returns:
            找到的股票實體，如果不存在則回傳 None
        """
        with get_session() as session:
            stock_schema = session.query(StocksSchema).filter_by(symbol=symbol.upper()).first()
            
            if stock_schema:
                logger.db_info(f"Fetch by symbol={symbol} table={self.table_name} result=found")
                return self._schema_to_entity(stock_schema)
            else:
                logger.db_info(f"Fetch by symbol={symbol} table={self.table_name} result=not_found")
                return None
    
    def find_all(
        self,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> List[StockEntity]:
        """
        查詢所有股票
        
        Args:
            limit: 限制筆數
            offset: 偏移量
            is_active: 是否啟用（None 表示不篩選）
            
        Returns:
            股票實體列表
        """
        with get_session() as session:
            query = session.query(StocksSchema)
            
            if is_active is not None:
                query = query.filter_by(is_active=is_active)
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            stock_schemas = query.all()
            stocks = [self._schema_to_entity(schema) for schema in stock_schemas]
            
            logger.db_info(f"Query table={self.table_name} filters=is_active={is_active} count={len(stocks)}")
            return stocks
    
    def find_by_exchange(
        self,
        exchange: str,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[StockEntity]:
        """
        根據交易所查詢股票
        
        Args:
            exchange: 交易所代碼
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            股票實體列表
        """
        with get_session() as session:
            query = session.query(StocksSchema).filter_by(exchange=exchange.upper())
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            stock_schemas = query.all()
            stocks = [self._schema_to_entity(schema) for schema in stock_schemas]
            
            logger.db_info(f"Query by exchange={exchange} table={self.table_name} count={len(stocks)}")
            return stocks
    
    def find_by_exchanges(
        self,
        exchanges: List[str],
        is_active: Optional[bool] = True,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[StockEntity]:
        """
        根據多個交易所查詢股票
        
        Args:
            exchanges: 交易所代碼列表
            is_active: 是否啟用（預設為 True，只查詢 is_active=True 的股票）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            股票實體列表
        """
        with get_session() as session:
            # 將交易所代碼轉為大寫
            exchanges_upper = [ex.upper() for ex in exchanges]
            
            query = session.query(StocksSchema).filter(StocksSchema.exchange.in_(exchanges_upper))
            
            # 只查詢 is_active=True 的股票
            if is_active is not None:
                query = query.filter(StocksSchema.is_active == is_active)
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            stock_schemas = query.all()
            stocks = [self._schema_to_entity(schema) for schema in stock_schemas]
            
            logger.db_info(f"Query by exchanges={exchanges_upper} is_active={is_active} table={self.table_name} count={len(stocks)}")
            return stocks
    
    def exists_by_symbol(self, symbol: str) -> bool:
        """
        檢查股票代碼是否存在
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否存在
        """
        with get_session() as session:
            exists = session.query(StocksSchema).filter_by(symbol=symbol.upper()).first() is not None
            logger.db_info(f"Check symbol exists={exists} table={self.table_name} symbol={symbol}")
            return exists
    
    def count(self, is_active: Optional[bool] = None) -> int:
        """
        計算股票總數
        
        Args:
            is_active: 是否啟用（None 表示不篩選）
            
        Returns:
            股票總數
        """
        with get_session() as session:
            query = session.query(StocksSchema)
            
            if is_active is not None:
                query = query.filter_by(is_active=is_active)
            
            count = query.count()
            logger.db_info(f"Count table={self.table_name} filters=is_active={is_active} count={count}")
            return count
    
    def delete(self, stock_id: int) -> bool:
        """
        刪除股票
        
        注意：stocks 表的主鍵是 symbol，此方法不適用
        此方法保留以符合介面，但會回傳 False
        
        Args:
            stock_id: 股票 ID（不適用，因為主鍵是 symbol）
            
        Returns:
            False（因為主鍵是 symbol）
        """
        logger.db_info(f"Delete by id not supported for stocks table (primary key is symbol)")
        return False
    
    def _entity_to_schema(self, stock: StockEntity) -> StocksSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            stock: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StocksSchema(
            symbol=stock.symbol,
            name=stock.name,
            listed_date=stock.listed_date,
            exchange=stock.exchange,
            is_active=stock.is_active
        )
    
    def _schema_to_entity(self, stock_schema: StocksSchema) -> StockEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            stock_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 注意：Stock Entity 需要 id，但 stocks 表沒有 id 欄位
        # 使用 symbol 的 hash 作為臨時 id，或使用 0
        return StockEntity(
            id=0,  # stocks 表沒有 id 欄位
            symbol=stock_schema.symbol,
            name=stock_schema.name,
            listed_date=stock_schema.listed_date,
            exchange=stock_schema.exchange,
            is_active=stock_schema.is_active
        )
    
    def _update_schema_from_entity(self, stock_schema: StocksSchema, stock: StockEntity):
        """
        從 Domain 實體更新 ORM Schema
        
        Args:
            stock_schema: 要更新的 ORM Schema
            stock: Domain 實體
        """
        stock_schema.name = stock.name
        stock_schema.listed_date = stock.listed_date
        stock_schema.exchange = stock.exchange
        stock_schema.is_active = stock.is_active




