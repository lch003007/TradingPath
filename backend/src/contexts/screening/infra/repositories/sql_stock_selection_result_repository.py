"""
sql_stock_selection_result_repository.py - StockSelectionResult Repository 實作
使用 SQLAlchemy 實作 StockSelectionResultRepository 介面
"""

import json
from typing import Optional, List
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy import desc

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.screening.infra.schema.stock_selection_results import StockSelectionResults as StockSelectionResultsSchema
from src.contexts.screening.domain.entities.stock_selection_result import StockSelectionResult as StockSelectionResultEntity
from src.contexts.screening.domain.entities.value_objects.selection_type import SelectionType
from src.contexts.screening.domain.repositories.stock_selection_result_repository import StockSelectionResultRepository
from src.core.logger.logger import logger


class SqlStockSelectionResultRepository(BaseRepository[StockSelectionResultsSchema], StockSelectionResultRepository):
    """
    StockSelectionResult Repository 實作
    
    繼承 BaseRepository 和實作 StockSelectionResultRepository 介面
    負責 StockSelectionResult 實體的資料存取
    """
    
    def __init__(self):
        """初始化 StockSelectionResult Repository"""
        super().__init__(StockSelectionResultsSchema)
    
    def find_by_id(self, selection_id: int) -> Optional[StockSelectionResultEntity]:
        """
        根據選股結果 ID 查詢選股結果
        
        Args:
            selection_id: 選股結果 ID（整數）
            
        Returns:
            選股結果實體，如果不存在則返回 None
        """
        with get_session() as session:
            result_schema = session.query(StockSelectionResultsSchema).filter_by(selection_id=selection_id).first()
            
            if result_schema:
                logger.db_info(f"Fetch by selection_id={selection_id} table={self.table_name} result=found")
                return self._schema_to_entity(result_schema)
            else:
                logger.db_info(f"Fetch by selection_id={selection_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(
        self,
        user_id: int,
        limit: Optional[int] = None
    ) -> List[StockSelectionResultEntity]:
        """
        根據使用者 ID 查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        with get_session() as session:
            query = session.query(StockSelectionResultsSchema).filter_by(user_id=user_id).order_by(desc(StockSelectionResultsSchema.generated_at))
            
            if limit:
                query = query.limit(limit)
            
            result_schemas = query.all()
            results = [self._schema_to_entity(schema) for schema in result_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(results)}")
            return results
    
    def find_by_user_id_and_type(
        self,
        user_id: int,
        selection_type: SelectionType,
        limit: Optional[int] = None
    ) -> List[StockSelectionResultEntity]:
        """
        根據使用者 ID 和選股類型查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            selection_type: 選股結果類型
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        with get_session() as session:
            query = session.query(StockSelectionResultsSchema).filter_by(
                user_id=user_id,
                type=str(selection_type)  # 將 SelectionType 轉換為字串
            ).order_by(desc(StockSelectionResultsSchema.generated_at))
            
            if limit:
                query = query.limit(limit)
            
            result_schemas = query.all()
            results = [self._schema_to_entity(schema) for schema in result_schemas]
            
            logger.db_info(f"Query by user_id={user_id} type={str(selection_type)} table={self.table_name} count={len(results)}")
            return results
    
    def find_by_user_id_and_date_range(
        self,
        user_id: int,
        start_date: datetime,
        end_date: datetime,
        limit: Optional[int] = None
    ) -> List[StockSelectionResultEntity]:
        """
        根據使用者 ID 和日期範圍查詢選股結果列表
        
        Args:
            user_id: 使用者 ID（整數）
            start_date: 開始日期
            end_date: 結束日期
            limit: 查詢數量限制（可選）
            
        Returns:
            選股結果實體列表（按生成時間倒序）
        """
        with get_session() as session:
            query = session.query(StockSelectionResultsSchema).filter(
                StockSelectionResultsSchema.user_id == user_id,
                StockSelectionResultsSchema.generated_at >= start_date,
                StockSelectionResultsSchema.generated_at <= end_date
            ).order_by(desc(StockSelectionResultsSchema.generated_at))
            
            if limit:
                query = query.limit(limit)
            
            result_schemas = query.all()
            results = [self._schema_to_entity(schema) for schema in result_schemas]
            
            logger.db_info(f"Query by user_id={user_id} date_range=[{start_date}, {end_date}] table={self.table_name} count={len(results)}")
            return results
    
    def save(self, selection_result: StockSelectionResultEntity) -> StockSelectionResultEntity:
        """
        儲存選股結果（新增或更新）
        
        Args:
            selection_result: 要儲存的選股結果實體
            
        Returns:
            儲存後的選股結果實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 selection_id 為 0 或 None，表示新實體，需要插入
                if selection_result.selection_id == 0 or selection_result.selection_id is None:
                    result_schema = self._entity_to_schema(selection_result)
                    # 設置 selection_id 為 None，讓資料庫自動生成
                    result_schema.selection_id = None
                    session.add(result_schema)
                    session.flush()
                    # 更新實體的 selection_id 為資料庫生成的值
                    selection_result.selection_id = result_schema.selection_id
                    logger.db_info(f"Insert success table={self.table_name} selection_id={selection_result.selection_id}")
                else:
                    # 嘗試查詢現有選股結果
                    result_schema = session.query(StockSelectionResultsSchema).filter_by(selection_id=selection_result.selection_id).first()
                    
                    if result_schema:
                        # 更新現有選股結果
                        self._update_schema_from_entity(result_schema, selection_result)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} selection_id={selection_result.selection_id}")
                    else:
                        # 如果不存在但 selection_id 不為 0，則插入（可能是在其他 session 中創建的）
                        result_schema = self._entity_to_schema(selection_result)
                        session.add(result_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} selection_id={selection_result.selection_id}")
                
                return selection_result
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} selection_id={selection_result.selection_id} error={type(e).__name__}")
                raise
    
    def delete(self, selection_id: int) -> bool:
        """
        刪除選股結果
        
        Args:
            selection_id: 選股結果 ID（整數）
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                result_schema = session.query(StockSelectionResultsSchema).filter_by(selection_id=selection_id).first()
                
                if result_schema:
                    session.delete(result_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} selection_id={selection_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} selection_id={selection_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} selection_id={selection_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, selection_result: StockSelectionResultEntity) -> StockSelectionResultsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            selection_result: Domain 實體
            
        Returns:
            ORM Schema
        """
        return StockSelectionResultsSchema(
            selection_id=selection_result.selection_id,
            user_id=selection_result.user_id,
            type=str(selection_result.type),  # 將 SelectionType 轉換為字串
            symbols=json.dumps(selection_result.symbols),  # 將 List[str] 轉換為 JSON 字串
            generated_at=selection_result.generated_at
        )
    
    def _schema_to_entity(self, result_schema: StockSelectionResultsSchema) -> StockSelectionResultEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            result_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 將 JSON 字串轉換為 List[str]
        symbols = json.loads(result_schema.symbols) if result_schema.symbols else []
        
        # 將字串轉換為 SelectionType
        selection_type = SelectionType.create(result_schema.type)
        
        return StockSelectionResultEntity(
            selection_id=result_schema.selection_id,
            user_id=result_schema.user_id,
            type=selection_type,
            symbols=symbols,
            generated_at=result_schema.generated_at
        )
    
    def _update_schema_from_entity(self, result_schema: StockSelectionResultsSchema, selection_result: StockSelectionResultEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            result_schema: ORM Schema
            selection_result: Domain 實體
        """
        result_schema.user_id = selection_result.user_id
        result_schema.type = str(selection_result.type)  # 將 SelectionType 轉換為字串
        result_schema.symbols = json.dumps(selection_result.symbols)  # 將 List[str] 轉換為 JSON 字串
        result_schema.generated_at = selection_result.generated_at


