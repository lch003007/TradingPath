"""
dynamic_field_repository_impl.py - Dynamic Field Repository 實作
使用 SQLAlchemy 實作 DynamicFieldRepository 介面
"""

from typing import Optional, List
from datetime import date
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.indicator_engine.infra.schema.dynamic_fields import DynamicFields as DynamicFieldsSchema
from src.contexts.indicator_engine.domain.entities.dynamic_field import DynamicField as DynamicFieldEntity
from src.contexts.indicator_engine.domain.repositories.dynamic_field_repository import DynamicFieldRepository
from src.core.logger.logger import logger


class SqlDynamicFieldRepository(BaseRepository[DynamicFieldsSchema], DynamicFieldRepository):
    """
    Dynamic Field Repository 實作
    
    繼承 BaseRepository 和實作 DynamicFieldRepository 介面
    負責 DynamicField 實體的資料存取
    注意：dynamic_fields 表使用複合主鍵 (backtest_id, symbol, date, field_name)，沒有單獨的 id
    """
    
    def __init__(self):
        """初始化 Dynamic Field Repository"""
        super().__init__(DynamicFieldsSchema)
    
    def save(self, dynamic_field: DynamicFieldEntity) -> DynamicFieldEntity:
        """
        儲存動態欄位
        
        Args:
            dynamic_field: 要儲存的動態欄位實體
            
        Returns:
            儲存後的動態欄位實體
        """
        with get_session() as session:
            try:
                field_schema = session.query(DynamicFieldsSchema).filter(
                    and_(
                        DynamicFieldsSchema.backtest_id == dynamic_field.backtest_id,
                        DynamicFieldsSchema.symbol == dynamic_field.symbol,
                        DynamicFieldsSchema.date == dynamic_field.date,
                        DynamicFieldsSchema.field_name == dynamic_field.field_name
                    )
                ).first()
                
                if field_schema:
                    # 更新現有動態欄位
                    self._update_schema_from_entity(field_schema, dynamic_field)
                    session.flush()
                    logger.db_info(
                        f"Update success table={self.table_name} "
                        f"backtest_id={dynamic_field.backtest_id} symbol={dynamic_field.symbol} "
                        f"date={dynamic_field.date} field_name={dynamic_field.field_name}"
                    )
                else:
                    # 新增動態欄位
                    field_schema = self._entity_to_schema(dynamic_field)
                    session.add(field_schema)
                    session.flush()
                    logger.db_info(
                        f"Insert success table={self.table_name} "
                        f"backtest_id={dynamic_field.backtest_id} symbol={dynamic_field.symbol} "
                        f"date={dynamic_field.date} field_name={dynamic_field.field_name}"
                    )
                
                return dynamic_field
                
            except IntegrityError as e:
                logger.db_error(
                    f"Save failed table={self.table_name} "
                    f"backtest_id={dynamic_field.backtest_id} symbol={dynamic_field.symbol} "
                    f"date={dynamic_field.date} field_name={dynamic_field.field_name} error={type(e).__name__}"
                )
                raise
    
    def find_by_id(self, field_id: int) -> Optional[DynamicFieldEntity]:
        """
        根據 ID 查詢動態欄位
        
        注意：dynamic_fields 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 None
        
        Args:
            field_id: 動態欄位 ID（不適用，因為使用複合主鍵）
            
        Returns:
            None（因為使用複合主鍵）
        """
        logger.db_info(f"Find by id not supported for dynamic_fields table (composite primary key)")
        return None
    
    def find_by_backtest_and_symbol_and_date(
        self,
        backtest_id: str,
        symbol: str,
        date: date,
        field_name: Optional[str] = None
    ) -> List[DynamicFieldEntity]:
        """
        根據回測 ID、股票代碼、日期和欄位名稱查詢動態欄位
        
        Args:
            backtest_id: 回測 ID
            symbol: 股票代碼
            date: 日期
            field_name: 欄位名稱（可選，用於篩選）
            
        Returns:
            動態欄位實體列表
        """
        with get_session() as session:
            query = session.query(DynamicFieldsSchema).filter(
                and_(
                    DynamicFieldsSchema.backtest_id == backtest_id,
                    DynamicFieldsSchema.symbol == symbol.upper(),
                    DynamicFieldsSchema.date == date
                )
            )
            
            if field_name:
                query = query.filter_by(field_name=field_name)
            
            field_schemas = query.all()
            fields = [self._schema_to_entity(schema) for schema in field_schemas]
            
            logger.db_info(
                f"Query by backtest_id={backtest_id} symbol={symbol} date={date} "
                f"field_name={field_name} table={self.table_name} count={len(fields)}"
            )
            return fields
    
    def find_by_backtest(
        self,
        backtest_id: str,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DynamicFieldEntity]:
        """
        根據回測 ID 查詢所有動態欄位
        
        Args:
            backtest_id: 回測 ID
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            動態欄位實體列表
        """
        with get_session() as session:
            query = session.query(DynamicFieldsSchema).filter_by(backtest_id=backtest_id)
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            field_schemas = query.all()
            fields = [self._schema_to_entity(schema) for schema in field_schemas]
            
            logger.db_info(f"Query by backtest_id={backtest_id} table={self.table_name} count={len(fields)}")
            return fields
    
    def find_all(
        self,
        backtest_id: Optional[str] = None,
        symbol: Optional[str] = None,
        field_name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DynamicFieldEntity]:
        """
        查詢所有動態欄位
        
        Args:
            backtest_id: 回測 ID（可選，用於篩選）
            symbol: 股票代碼（可選，用於篩選）
            field_name: 欄位名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            動態欄位實體列表
        """
        with get_session() as session:
            query = session.query(DynamicFieldsSchema)
            
            if backtest_id:
                query = query.filter_by(backtest_id=backtest_id)
            if symbol:
                query = query.filter_by(symbol=symbol.upper())
            if field_name:
                query = query.filter_by(field_name=field_name)
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            field_schemas = query.all()
            fields = [self._schema_to_entity(schema) for schema in field_schemas]
            
            logger.db_info(
                f"Query table={self.table_name} filters=backtest_id={backtest_id} "
                f"symbol={symbol} field_name={field_name} count={len(fields)}"
            )
            return fields
    
    def delete(self, field_id: int) -> bool:
        """
        刪除動態欄位
        
        注意：dynamic_fields 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 False
        
        Args:
            field_id: 動態欄位 ID（不適用，因為使用複合主鍵）
            
        Returns:
            False（因為使用複合主鍵）
        """
        logger.db_info(f"Delete by id not supported for dynamic_fields table (composite primary key)")
        return False
    
    def delete_by_backtest(self, backtest_id: str) -> int:
        """
        根據回測 ID 刪除所有動態欄位
        
        Args:
            backtest_id: 回測 ID
            
        Returns:
            刪除的筆數
        """
        with get_session() as session:
            try:
                deleted_count = session.query(DynamicFieldsSchema).filter_by(backtest_id=backtest_id).delete()
                session.flush()
                logger.db_info(f"Delete by backtest_id={backtest_id} table={self.table_name} count={deleted_count}")
                return deleted_count
                
            except Exception as e:
                logger.db_error(f"Delete by backtest_id failed table={self.table_name} backtest_id={backtest_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, dynamic_field: DynamicFieldEntity) -> DynamicFieldsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            dynamic_field: Domain 實體
            
        Returns:
            ORM Schema
        """
        return DynamicFieldsSchema(
            backtest_id=dynamic_field.backtest_id,
            symbol=dynamic_field.symbol,
            date=dynamic_field.date,
            field_name=dynamic_field.field_name,
            value=dynamic_field.value
        )
    
    def _schema_to_entity(self, field_schema: DynamicFieldsSchema) -> DynamicFieldEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            field_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 注意：DynamicField Entity 需要 id，但 dynamic_fields 表沒有 id 欄位
        # 使用 0 作為臨時 id
        return DynamicFieldEntity(
            id=0,  # dynamic_fields 表沒有 id 欄位
            backtest_id=field_schema.backtest_id,
            symbol=field_schema.symbol,
            date=field_schema.date,
            field_name=field_schema.field_name,
            value=field_schema.value
        )
    
    def _update_schema_from_entity(
        self,
        field_schema: DynamicFieldsSchema,
        dynamic_field: DynamicFieldEntity
    ) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            field_schema: ORM Schema
            dynamic_field: Domain 實體
        """
        field_schema.backtest_id = dynamic_field.backtest_id
        field_schema.symbol = dynamic_field.symbol
        field_schema.date = dynamic_field.date
        field_schema.field_name = dynamic_field.field_name
        field_schema.value = dynamic_field.value




