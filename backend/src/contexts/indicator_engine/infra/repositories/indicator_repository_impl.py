"""
indicator_repository_impl.py - Indicator Repository 實作
使用 SQLAlchemy 實作 IndicatorRepository 介面
"""

import json
from typing import Optional, List
from datetime import date, datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.indicator_engine.infra.schema.technical_indicators import TechnicalIndicators as TechnicalIndicatorsSchema
from src.contexts.indicator_engine.domain.entities.technical_indicator import TechnicalIndicator as TechnicalIndicatorEntity
from src.contexts.indicator_engine.domain.repositories.indicator_repository import IndicatorRepository
from src.core.logger.logger import logger


class SqlIndicatorRepository(BaseRepository[TechnicalIndicatorsSchema], IndicatorRepository):
    """
    Indicator Repository 實作
    
    繼承 BaseRepository 和實作 IndicatorRepository 介面
    負責 TechnicalIndicator 實體的資料存取
    注意：technical_indicators 表使用複合主鍵 (symbol, date, name)，沒有單獨的 id
    """
    
    def __init__(self):
        """初始化 Indicator Repository"""
        super().__init__(TechnicalIndicatorsSchema)
    
    def save(self, indicator: TechnicalIndicatorEntity) -> TechnicalIndicatorEntity:
        """
        儲存技術指標
        
        注意：此方法需要 symbol 和 date，但 TechnicalIndicator Entity 中沒有這些欄位
        此方法保留以符合介面，但實際使用時需要額外提供 symbol 和 date
        
        Args:
            indicator: 要儲存的技術指標實體
            
        Returns:
            儲存後的技術指標實體
            
        Raises:
            ValueError: 缺少必要的 symbol 或 date 資訊
        """
        # 注意：TechnicalIndicator Entity 沒有 symbol 和 date
        # 實際使用時需要從外部提供這些資訊
        raise NotImplementedError(
            "TechnicalIndicator Entity 缺少 symbol 和 date 欄位，"
            "請使用 save_with_symbol_and_date 方法"
        )
    
    def save_with_symbol_and_date(
        self,
        symbol: str,
        date: date,
        indicator: TechnicalIndicatorEntity
    ) -> TechnicalIndicatorEntity:
        """
        儲存技術指標（包含 symbol 和 date）
        
        Args:
            symbol: 股票代碼
            date: 日期
            indicator: 要儲存的技術指標實體
            
        Returns:
            儲存後的技術指標實體
        """
        with get_session() as session:
            try:
                indicator_schema = session.query(TechnicalIndicatorsSchema).filter(
                    and_(
                        TechnicalIndicatorsSchema.symbol == symbol.upper(),
                        TechnicalIndicatorsSchema.date == date,
                        TechnicalIndicatorsSchema.name == indicator.name
                    )
                ).first()
                
                if indicator_schema:
                    # 更新現有技術指標
                    self._update_schema_from_entity(indicator_schema, indicator, symbol, date)
                    session.flush()
                    logger.db_info(f"Update success table={self.table_name} symbol={symbol} date={date} name={indicator.name}")
                else:
                    # 新增技術指標
                    indicator_schema = self._entity_to_schema(indicator, symbol, date)
                    session.add(indicator_schema)
                    session.flush()
                    logger.db_info(f"Insert success table={self.table_name} symbol={symbol} date={date} name={indicator.name}")
                
                return indicator
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} symbol={symbol} date={date} name={indicator.name} error={type(e).__name__}")
                raise
    
    def find_by_id(self, indicator_id: int) -> Optional[TechnicalIndicatorEntity]:
        """
        根據 ID 查詢技術指標
        
        注意：technical_indicators 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 None
        
        Args:
            indicator_id: 技術指標 ID（不適用，因為使用複合主鍵）
            
        Returns:
            None（因為使用複合主鍵）
        """
        logger.db_info(f"Find by id not supported for technical_indicators table (composite primary key)")
        return None
    
    def find_by_name_and_params(
        self,
        name: str,
        parameters: dict,
        computed_at: datetime
    ) -> Optional[TechnicalIndicatorEntity]:
        """
        根據指標名稱、參數和計算時間查詢技術指標
        
        注意：此方法需要 symbol 和 date，但參數中沒有提供
        此方法保留以符合介面，但實際使用時需要額外提供 symbol 和 date
        
        Args:
            name: 指標名稱
            parameters: 指標參數
            computed_at: 計算時間
            
        Returns:
            None（因為缺少 symbol 和 date）
        """
        logger.db_info(f"Find by name and params requires symbol and date, which are not provided")
        return None
    
    def find_by_symbol_date_and_name(
        self,
        symbol: str,
        date: date,
        name: str
    ) -> Optional[TechnicalIndicatorEntity]:
        """
        根據股票代碼、日期和指標名稱查詢技術指標
        
        Args:
            symbol: 股票代碼
            date: 日期
            name: 指標名稱
            
        Returns:
            找到的技術指標實體，如果不存在則回傳 None
        """
        with get_session() as session:
            indicator_schema = session.query(TechnicalIndicatorsSchema).filter(
                and_(
                    TechnicalIndicatorsSchema.symbol == symbol.upper(),
                    TechnicalIndicatorsSchema.date == date,
                    TechnicalIndicatorsSchema.name == name.upper()
                )
            ).first()
            
            if indicator_schema:
                logger.db_info(f"Fetch by symbol={symbol} date={date} name={name} table={self.table_name} result=found")
                return self._schema_to_entity(indicator_schema)
            else:
                logger.db_info(f"Fetch by symbol={symbol} date={date} name={name} table={self.table_name} result=not_found")
                return None
    
    def find_all(
        self,
        name: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[TechnicalIndicatorEntity]:
        """
        查詢所有技術指標
        
        Args:
            name: 指標名稱（可選，用於篩選）
            limit: 限制筆數
            offset: 偏移量
            
        Returns:
            技術指標實體列表
        """
        with get_session() as session:
            query = session.query(TechnicalIndicatorsSchema)
            
            if name:
                query = query.filter_by(name=name.upper())
            
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            indicator_schemas = query.all()
            indicators = [self._schema_to_entity(schema) for schema in indicator_schemas]
            
            logger.db_info(f"Query table={self.table_name} filters=name={name} count={len(indicators)}")
            return indicators
    
    def delete(self, indicator_id: int) -> bool:
        """
        刪除技術指標
        
        注意：technical_indicators 表使用複合主鍵，沒有單獨的 id
        此方法保留以符合介面，但會回傳 False
        
        Args:
            indicator_id: 技術指標 ID（不適用，因為使用複合主鍵）
            
        Returns:
            False（因為使用複合主鍵）
        """
        logger.db_info(f"Delete by id not supported for technical_indicators table (composite primary key)")
        return False
    
    def delete_by_symbol_date_and_name(
        self,
        symbol: str,
        date: date,
        name: str
    ) -> bool:
        """
        根據股票代碼、日期和指標名稱刪除技術指標
        
        Args:
            symbol: 股票代碼
            date: 日期
            name: 指標名稱
            
        Returns:
            是否刪除成功
        """
        with get_session() as session:
            try:
                indicator_schema = session.query(TechnicalIndicatorsSchema).filter(
                    and_(
                        TechnicalIndicatorsSchema.symbol == symbol.upper(),
                        TechnicalIndicatorsSchema.date == date,
                        TechnicalIndicatorsSchema.name == name.upper()
                    )
                ).first()
                
                if indicator_schema:
                    session.delete(indicator_schema)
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
        indicator: TechnicalIndicatorEntity,
        symbol: str,
        date: date
    ) -> TechnicalIndicatorsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            indicator: Domain 實體
            symbol: 股票代碼
            date: 日期
            
        Returns:
            ORM Schema
        """
        return TechnicalIndicatorsSchema(
            symbol=symbol.upper(),
            date=date,
            name=indicator.name,
            parameters=json.dumps(indicator.parameters),  # 將字典轉換為 JSON 字串
            value=indicator.value,
            computed_at=indicator.computed_at
        )
    
    def _schema_to_entity(self, indicator_schema: TechnicalIndicatorsSchema) -> TechnicalIndicatorEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            indicator_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 注意：TechnicalIndicator Entity 需要 id，但 technical_indicators 表沒有 id 欄位
        # 使用 0 作為臨時 id
        return TechnicalIndicatorEntity(
            id=0,  # technical_indicators 表沒有 id 欄位
            name=indicator_schema.name,
            parameters=json.loads(indicator_schema.parameters),  # 將 JSON 字串轉換為字典
            value=indicator_schema.value,
            computed_at=indicator_schema.computed_at
        )
    
    def _update_schema_from_entity(
        self,
        indicator_schema: TechnicalIndicatorsSchema,
        indicator: TechnicalIndicatorEntity,
        symbol: str,
        date: date
    ) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            indicator_schema: ORM Schema
            indicator: Domain 實體
            symbol: 股票代碼
            date: 日期
        """
        indicator_schema.symbol = symbol.upper()
        indicator_schema.date = date
        indicator_schema.name = indicator.name
        indicator_schema.parameters = json.dumps(indicator.parameters)
        indicator_schema.value = indicator.value
        indicator_schema.computed_at = indicator.computed_at




