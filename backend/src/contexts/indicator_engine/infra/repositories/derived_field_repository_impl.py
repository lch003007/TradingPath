"""
derived_field_repository_impl.py - Derived Field Repository 實作
使用 SQLAlchemy 實作 DerivedFieldRepository 介面
"""

from typing import Optional, List
from datetime import date, datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.indicator_engine.infra.schema.derived_fields import DerivedFields as DerivedFieldsSchema
from src.contexts.indicator_engine.domain.entities.derived_field import DerivedField as DerivedFieldEntity
from src.contexts.indicator_engine.domain.repositories.derived_field_repository import DerivedFieldRepository
from src.core.logger.logger import logger


class SqlDerivedFieldRepository(BaseRepository[DerivedFieldsSchema], DerivedFieldRepository):
    """
    Derived Field Repository 實作
    
    繼承 BaseRepository 和實作 DerivedFieldRepository 介面
    負責 DerivedField 實體的資料存取
    注意：derived_fields 表使用複合主鍵 (symbol, date, name)，沒有單獨的 id
    """
    
    def __init__(self):
        """初始化 Derived Field Repository"""
        super().__init__(DerivedFieldsSchema)
    
    def save(self, derived_field: DerivedFieldEntity) -> DerivedFieldEntity:
        """
        儲存衍生欄位
        
        注意：此方法需要 symbol 和 date，但 DerivedField Entity 中沒有這些欄位
        此方法保留以符合介面，但實際使用時需要額外提供 symbol 和 date
        
        Args:
            derived_field: 要儲存的衍生欄位實體
            
        Returns:
            儲存後的衍生欄位實體
            
        Raises:
            NotImplementedError: 缺少必要的 symbol 或 date 資訊
        """
        raise NotImplementedError(
            "DerivedField Entity 缺少 symbol 和 date 欄位，"
            "請使用 save_with_symbol_and_date 方法"
        )
    
    def save_with_symbol_and_date(
        self,
        symbol: str,
        date: date,
        derived_field: DerivedFieldEntity
    ) -> DerivedFieldEntity:
        """
        儲存衍生欄位（包含 symbol 和 date）
        
        Args:
            symbol: 股票代碼
            date: 日期
            derived_field: 要儲存的衍生欄位實體
            
        Returns:
            儲存後的衍生欄位實體
        """
        with get_session() as session:
            try:
                field_schema = session.query(DerivedFieldsSchema).filter(
                    and_(
                        DerivedFieldsSchema.symbol == symbol.upper(),
                        DerivedFieldsSchema.date == date,
                        DerivedFieldsSchema.name == derived_field.name
                    )
                ).first()
                
                if field_schema:
                    # 更新現有衍生欄位
                    self._update_schema_from_entity(field_schema, derived_field, symbol, date)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={symbol} date={date} name={derived_field.name}")
                else:
                    # 新增衍生欄位
                    field_schema = self._entity_to_schema(derived_field, symbol, date)
                    session.add(field_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={symbol} date={date} name={derived_field.name}")
                
                return derived_field
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={symbol} date={date} name={derived_field.name} error={type(e).__name__}")
                raise
    
    def find_by_id(self, field_id: int) -> Optional[DerivedFieldEntity]:
        """
        根據 ID 查詢衍生欄位
        
        注意：derived_fields 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 None
        
        Args:
            field_id: 衍生欄位 ID（不適用，因為使用複合主鍵）
            
        Returns:
            None（因為使用複合主鍵）
        """
        logger.db_info(f"Find by id not supported for derived_fields table (composite primary key)")
        return None
    
    def find_by_name(
        self,
        name: str,
        computed_at: datetime
    ) -> Optional[DerivedFieldEntity]:
        """
        根據欄位名稱和計算時間查詢衍生欄位
        
        注意：此方法需要 symbol 和 date，但參數中沒有提供
        此方法保留以符合介面，但實際使用時需要額外提供 symbol 和 date
        
        Args:
            name: 欄位名稱
            computed_at: 計算時間
            
        Returns:
            None（因為缺少 symbol 和 date）
        """
        logger.db_info(f"Find by name requires symbol and date, which are not provided")
        return None
    
    def find_by_symbol_date_and_name(
        self,
        symbol: str,
        date: date,
        name: str
    ) -> Optional[DerivedFieldEntity]:
        """
        根據股票代碼、日期和欄位名稱查詢衍生欄位
        
        Args:
            symbol: 股票代碼
            date: 日期
            name: 欄位名稱
            
        Returns:
            找到的衍生欄位實體，如果不存在則回傳 None
        """
        with get_session() as session:
            field_schema = session.query(DerivedFieldsSchema).filter(
                and_(
                    DerivedFieldsSchema.symbol == symbol.upper(),
                    DerivedFieldsSchema.date == date,
                    DerivedFieldsSchema.name == name
                )
            ).first()
            
            if field_schema:
                logger.db_info(f"Fetch by symbol={symbol} date={date} name={name} table={self.table_name} result=found")
                return self._schema_to_entity(field_schema)
            else:
                logger.db_info(f"Fetch by symbol={symbol} date={date} name={name} table={self.table_name} result=not_found")
                return None
    
    def find_all(
        self,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DerivedFieldEntity]:
        """
        查詢所有衍生欄位
        
        Args:
            name: 欄位名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            衍生欄位實體列表
        """
        with get_session() as session:
            query = session.query(DerivedFieldsSchema)
            
            if name:
                query = query.filter_by(name=name)
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            field_schemas = query.all()
            fields = [self._schema_to_entity(schema) for schema in field_schemas]
            
            logger.db_info(f"Query table={self.table_name} filters=name={name} count={len(fields)}")
            return fields
    
    def delete(self, field_id: int) -> bool:
        """
        刪除衍生欄位
        
        注意：derived_fields 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 False
        
        Args:
            field_id: 衍生欄位 ID（不適用，因為使用複合主鍵）
            
        Returns:
            False（因為使用複合主鍵）
        """
        logger.db_info(f"Delete by id not supported for derived_fields table (composite primary key)")
        return False
    
    def delete_by_symbol_date_and_name(
        self,
        symbol: str,
        date: date,
        name: str
    ) -> bool:
        """
        根據股票代碼、日期和欄位名稱刪除衍生欄位
        
        Args:
            symbol: 股票代碼
            date: 日期
            name: 欄位名稱
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                field_schema = session.query(DerivedFieldsSchema).filter(
                    and_(
                        DerivedFieldsSchema.symbol == symbol.upper(),
                        DerivedFieldsSchema.date == date,
                        DerivedFieldsSchema.name == name
                    )
                ).first()
                
                if field_schema:
                    session.delete(field_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} symbol={symbol} date={date} name={name}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} symbol={symbol} date={date} name={name} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} symbol={symbol} date={date} name={name} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(
        self,
        derived_field: DerivedFieldEntity,
        symbol: str,
        date: date
    ) -> DerivedFieldsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            derived_field: Domain 實體
            symbol: 股票代碼
            date: 日期
            
        Returns:
            ORM Schema
        """
        return DerivedFieldsSchema(
            symbol=symbol.upper(),
            date=date,
            name=derived_field.name,
            expression=derived_field.expression,
            value=derived_field.value,
            computed_at=derived_field.computed_at
        )
    
    def _schema_to_entity(self, field_schema: DerivedFieldsSchema) -> DerivedFieldEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            field_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 注意：DerivedField Entity 需要 id，但 derived_fields 表沒有 id 欄位
        # 使用 0 作為臨時 id
        return DerivedFieldEntity(
            id=0,  # derived_fields 表沒有 id 欄位
            name=field_schema.name,
            expression=field_schema.expression,
            value=field_schema.value,
            computed_at=field_schema.computed_at
        )
    
    def _update_schema_from_entity(
        self,
        field_schema: DerivedFieldsSchema,
        derived_field: DerivedFieldEntity,
        symbol: str,
        date: date
    ) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            field_schema: ORM Schema
            derived_field: Domain 實體
            symbol: 股票代碼
            date: 日期
        """
        field_schema.symbol = symbol.upper()
        field_schema.date = date
        field_schema.name = derived_field.name
        field_schema.expression = derived_field.expression
        field_schema.value = derived_field.value
        field_schema.computed_at = derived_field.computed_at




