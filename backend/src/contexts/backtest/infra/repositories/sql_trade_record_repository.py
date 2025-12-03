"""
sql_trade_record_repository.py - TradeRecordRepository 實作
使用 SQLAlchemy 實作 TradeRecordRepository 介面
"""

from typing import List
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.trade_records import TradeRecords as TradeRecordsSchema
from src.contexts.backtest.domain.entities.trade_record import TradeRecord as TradeRecordEntity
from src.contexts.backtest.domain.repositories.trade_record_repository import TradeRecordRepository
from src.contexts.backtest.domain.entities.value_objects.trade_action import TradeAction
from src.core.logger.logger import logger


class SqlTradeRecordRepository(BaseRepository[TradeRecordsSchema], TradeRecordRepository):
    """
    TradeRecordRepository 實作
    
    繼承 BaseRepository 和實作 TradeRecordRepository 介面
    負責 TradeRecord 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 TradeRecordRepository"""
        super().__init__(TradeRecordsSchema)
    
    def save(self, trade_record: TradeRecordEntity) -> TradeRecordEntity:
        """
        儲存交易紀錄（新增或更新）
        
        Args:
            trade_record: 要儲存的交易紀錄實體
            
        Returns:
            儲存後的交易紀錄實體
        """
        with get_session() as session:
            try:
                record_schema = session.query(TradeRecordsSchema).filter_by(
                    backtest_id=trade_record.backtest_id,
                    symbol=trade_record.symbol,
                    date=trade_record.date,
                    action=str(trade_record.action)
                ).first()
                
                if record_schema:
                    # 更新現有紀錄
                    self._update_schema_from_entity(record_schema, trade_record)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} backtest_id={trade_record.backtest_id} symbol={trade_record.symbol} date={trade_record.date}")
                else:
                    # 新增紀錄
                    record_schema = self._entity_to_schema(trade_record)
                    session.add(record_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} backtest_id={trade_record.backtest_id} symbol={trade_record.symbol} date={trade_record.date}")
                
                return trade_record
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_id={trade_record.backtest_id} error={type(e).__name__}")
                raise
    
    def find_by_backtest_id(self, backtest_id: str) -> List[TradeRecordEntity]:
        """
        根據回測任務 ID 查詢交易紀錄列表
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            交易紀錄實體列表
        """
        with get_session() as session:
            record_schemas = session.query(TradeRecordsSchema).filter_by(
                backtest_id=backtest_id
            ).order_by(TradeRecordsSchema.date, TradeRecordsSchema.symbol).all()
            records = [self._schema_to_entity(schema) for schema in record_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} table={self.table_name} count={len(records)}")
            return records
    
    def find_by_backtest_id_and_symbol(
        self,
        backtest_id: str,
        symbol: str
    ) -> List[TradeRecordEntity]:
        """
        根據回測任務 ID 和股票代碼查詢交易紀錄列表
        
        Args:
            backtest_id: 回測任務 ID
            symbol: 股票代碼
            
        Returns:
            交易紀錄實體列表
        """
        with get_session() as session:
            record_schemas = session.query(TradeRecordsSchema).filter_by(
                backtest_id=backtest_id,
                symbol=symbol
            ).order_by(TradeRecordsSchema.date).all()
            records = [self._schema_to_entity(schema) for schema in record_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} symbol={symbol} table={self.table_name} count={len(records)}")
            return records
    
    def delete_by_backtest_id(self, backtest_id: str) -> bool:
        """
        刪除指定回測任務的所有交易紀錄
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                deleted_count = session.query(TradeRecordsSchema).filter_by(backtest_id=backtest_id).delete()
                session.flush()
                
                logger.db_info(f"Delete by backtest_id={backtest_id} table={self.table_name} count={deleted_count}")
                return deleted_count > 0
                
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, trade_record: TradeRecordEntity) -> TradeRecordsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            trade_record: Domain 實體
            
        Returns:
            ORM Schema
        """
        return TradeRecordsSchema(
            backtest_id=trade_record.backtest_id,
            symbol=trade_record.symbol,
            date=trade_record.date,
            action=str(trade_record.action),
            price=trade_record.price,
            quantity=trade_record.quantity,
            fee=trade_record.fee
        )
    
    def _schema_to_entity(self, record_schema: TradeRecordsSchema) -> TradeRecordEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            record_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 建立 TradeAction 值物件
        action = TradeAction.create(record_schema.action)
        
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return TradeRecordEntity(
            backtest_id=record_schema.backtest_id,
            symbol=record_schema.symbol,
            date=record_schema.date,
            action=action,
            price=record_schema.price,
            quantity=record_schema.quantity,
            fee=record_schema.fee
        )
    
    def _update_schema_from_entity(self, record_schema: TradeRecordsSchema, trade_record: TradeRecordEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            record_schema: ORM Schema
            trade_record: Domain 實體
        """
        record_schema.price = trade_record.price
        record_schema.quantity = trade_record.quantity
        record_schema.fee = trade_record.fee

