"""
stock_update_history_repository_impl.py - StockUpdateHistory Repository 實作
使用 SQLAlchemy 實作 StockUpdateHistory Repository 介面
"""

from typing import Optional, List, Dict
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.market_data.infra.schema.stock_update_history import StockUpdateHistory as StockUpdateHistorySchema
from src.contexts.market_data.domain.entities.stock_update_history import StockUpdateHistory as StockUpdateHistoryEntity
from src.contexts.market_data.domain.repositories.stock_update_history_repository import StockUpdateHistoryRepository
from src.core.logger.logger import logger


class SqlStockUpdateHistoryRepository(BaseRepository[StockUpdateHistorySchema], StockUpdateHistoryRepository):
    """
    StockUpdateHistory Repository 實作
    
    繼承 BaseRepository 和實作 StockUpdateHistoryRepository 介面
    負責 StockUpdateHistory 實體的資料存取
    """
    
    def __init__(self):
        """初始化 StockUpdateHistory Repository"""
        super().__init__(StockUpdateHistorySchema)
    
    def save(self, history: StockUpdateHistoryEntity) -> StockUpdateHistoryEntity:
        """
        儲存或更新股票更新歷史
        
        Args:
            history: 要儲存的股票更新歷史實體
            
        Returns:
            儲存後的股票更新歷史實體
        """
        with get_session() as session:
            try:
                history_schema = session.query(StockUpdateHistorySchema).filter_by(symbol=history.symbol).first()
                
                if history_schema:
                    # 更新現有記錄
                    history_schema.updated_at = history.updated_at
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={history.symbol}")
                else:
                    # 新增記錄
                    history_schema = self._entity_to_schema(history)
                    session.add(history_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={history.symbol}")
                
                return history
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={history.symbol} error={type(e).__name__}")
                raise
    
    def find_by_symbol(self, symbol: str) -> Optional[StockUpdateHistoryEntity]:
        """
        根據股票代碼查詢股票更新歷史
        
        Args:
            symbol: 股票代碼
            
        Returns:
            找到的股票更新歷史實體，如果不存在則回傳 None
        """
        with get_session() as session:
            history_schema = session.query(StockUpdateHistorySchema).filter_by(symbol=symbol.upper()).first()
            
            if not history_schema:
                logger.db_info(f"Query by symbol={symbol} table={self.table_name} result=not_found")
                return None
            
            history = self._schema_to_entity(history_schema)
            logger.db_info(f"Query by symbol={symbol} table={self.table_name} result=found")
            return history
    
    def update_or_create(self, symbol: str, updated_at: datetime = None) -> StockUpdateHistoryEntity:
        """
        更新或創建股票更新歷史
        
        如果該 symbol 存在，則更新 updated_at
        如果不存在，則創建新記錄
        
        Args:
            symbol: 股票代碼
            updated_at: 更新時間（如果為 None 則使用當前時間）
            
        Returns:
            更新或創建後的股票更新歷史實體
        """
        if updated_at is None:
            updated_at = datetime.now()
        
        with get_session() as session:
            try:
                symbol_upper = symbol.upper()
                history_schema = session.query(StockUpdateHistorySchema).filter_by(symbol=symbol_upper).first()
                
                if history_schema:
                    # 更新現有記錄
                    history_schema.updated_at = updated_at
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={symbol_upper}")
                else:
                    # 創建新記錄
                    history_schema = StockUpdateHistorySchema(
                        symbol=symbol_upper,
                        updated_at=updated_at
                    )
                    session.add(history_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={symbol_upper}")
                
                return self._schema_to_entity(history_schema)
                
            except IntegrityError as e:
                logger.db_error(f"Update or create failed table={self.table_name} symbol={symbol} error={type(e).__name__}")
                raise
    
    def is_updated_today(self, symbol: str) -> bool:
        """
        檢查指定股票是否在今天更新過
        
        Args:
            symbol: 股票代碼
            
        Returns:
            是否在今天更新過（如果記錄不存在則返回 False）
        """
        history = self.find_by_symbol(symbol)
        if history is None:
            return False
        return history.is_updated_today()
    
    def find_by_symbols(self, symbols: List[str]) -> Dict[str, Optional[StockUpdateHistoryEntity]]:
        """
        批次查詢多個股票的更新歷史
        
        Args:
            symbols: 股票代碼列表
            
        Returns:
            字典，key 為股票代碼（大寫），value 為股票更新歷史實體（如果不存在則為 None）
        """
        if not symbols:
            return {}
        
        with get_session() as session:
            symbols_upper = [s.upper() for s in symbols]
            history_schemas = session.query(StockUpdateHistorySchema).filter(
                StockUpdateHistorySchema.symbol.in_(symbols_upper)
            ).all()
            
            # 建立 symbol -> history 的映射
            result = {symbol: None for symbol in symbols_upper}
            for schema in history_schemas:
                result[schema.symbol] = self._schema_to_entity(schema)
            
            logger.db_info(f"Batch query table={self.table_name} requested={len(symbols_upper)} found={len(history_schemas)}")
            return result
    
    def _entity_to_schema(self, entity: StockUpdateHistoryEntity) -> StockUpdateHistorySchema:
        """
        將領域實體轉換為 ORM Schema
        
        Args:
            entity: 領域實體
            
        Returns:
            ORM Schema
        """
        return StockUpdateHistorySchema(
            symbol=entity.symbol,
            updated_at=entity.updated_at
        )
    
    def _schema_to_entity(self, schema: StockUpdateHistorySchema) -> StockUpdateHistoryEntity:
        """
        將 ORM Schema 轉換為領域實體
        
        Args:
            schema: ORM Schema
            
        Returns:
            領域實體
        """
        return StockUpdateHistoryEntity(
            symbol=schema.symbol,
            updated_at=schema.updated_at
        )

