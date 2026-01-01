"""
sql_backtest_history_repository.py - BacktestHistoryRepository 實作
使用 SQLAlchemy 實作 BacktestHistoryRepository 介面
"""

import json
from typing import List, Optional
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.backtest.infra.schema.backtest_history import BacktestHistory as BacktestHistorySchema
from src.contexts.backtest.domain.entities.backtest_history import BacktestHistory as BacktestHistoryEntity
from src.contexts.backtest.domain.repositories.backtest_history_repository import BacktestHistoryRepository
from src.core.logger.logger import logger


class SqlBacktestHistoryRepository(BaseRepository[BacktestHistorySchema], BacktestHistoryRepository):
    """
    BacktestHistoryRepository 實作
    
    繼承 BaseRepository 和實作 BacktestHistoryRepository 介面
    負責 BacktestHistory 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 BacktestHistoryRepository"""
        super().__init__(BacktestHistorySchema)
    
    def save(self, backtest_history: BacktestHistoryEntity) -> BacktestHistoryEntity:
        """
        儲存回測歷史紀錄（新增或更新）
        
        Args:
            backtest_history: 要儲存的回測歷史紀錄實體
            
        Returns:
            儲存後的回測歷史紀錄實體（包含自動生成的 backtest_record_id）
        """
        with get_session() as session:
            try:
                # 如果 backtest_record_id 為 0 或 None，表示新實體，需要插入
                if backtest_history.backtest_record_id == 0 or backtest_history.backtest_record_id is None:
                    history_schema = self._entity_to_schema(backtest_history)
                    # 設置 backtest_record_id 為 None，讓資料庫自動生成
                    history_schema.backtest_record_id = None
                    session.add(history_schema)
                    session.flush()
                    # 更新實體的 backtest_record_id 為資料庫生成的值
                    backtest_history.backtest_record_id = history_schema.backtest_record_id
                    logger.db_info(f"Insert success table={self.table_name} backtest_record_id={backtest_history.backtest_record_id}")
                else:
                    # 嘗試查詢現有紀錄
                    history_schema = session.query(BacktestHistorySchema).filter_by(
                        backtest_record_id=backtest_history.backtest_record_id
                    ).first()
                    
                    if history_schema:
                        # 更新現有紀錄
                        self._update_schema_from_entity(history_schema, backtest_history)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} backtest_record_id={backtest_history.backtest_record_id}")
                    else:
                        # 如果不存在但 backtest_record_id 不為 0，則插入（可能是在其他 session 中創建的）
                        history_schema = self._entity_to_schema(backtest_history)
                        session.add(history_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} backtest_record_id={backtest_history.backtest_record_id}")
                
                return backtest_history
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} backtest_record_id={backtest_history.backtest_record_id} error={type(e).__name__}")
                raise
    
    def find_by_id(self, backtest_record_id: int) -> Optional[BacktestHistoryEntity]:
        """
        根據 ID 查詢回測歷史紀錄
        
        Args:
            backtest_record_id: 回測紀錄 ID
            
        Returns:
            回測歷史紀錄實體，如果不存在則返回 None
        """
        with get_session() as session:
            history_schema = session.query(BacktestHistorySchema).filter_by(
                backtest_record_id=backtest_record_id
            ).first()
            
            if history_schema:
                logger.db_info(f"Fetch by backtest_record_id={backtest_record_id} table={self.table_name} result=found")
                return self._schema_to_entity(history_schema)
            else:
                logger.db_info(f"Fetch by backtest_record_id={backtest_record_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_user_id(self, user_id: int) -> List[BacktestHistoryEntity]:
        """
        根據使用者 ID 查詢回測歷史紀錄列表
        
        Args:
            user_id: 使用者 ID
            
        Returns:
            回測歷史紀錄實體列表（按執行時間倒序）
        """
        with get_session() as session:
            history_schemas = session.query(BacktestHistorySchema).filter_by(
                user_id=user_id
            ).order_by(BacktestHistorySchema.executed_at.desc()).all()
            histories = [self._schema_to_entity(schema) for schema in history_schemas]
            
            logger.db_info(f"Query by user_id={user_id} table={self.table_name} count={len(histories)}")
            return histories
    
    def find_by_strategy_id(self, strategy_id: int) -> List[BacktestHistoryEntity]:
        """
        根據策略 ID 查詢回測歷史紀錄列表
        
        Args:
            strategy_id: 策略 ID
            
        Returns:
            回測歷史紀錄實體列表（按執行時間倒序）
        """
        with get_session() as session:
            history_schemas = session.query(BacktestHistorySchema).filter_by(
                strategy_id=strategy_id
            ).order_by(BacktestHistorySchema.executed_at.desc()).all()
            histories = [self._schema_to_entity(schema) for schema in history_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(histories)}")
            return histories
    
    def find_by_backtest_id(self, backtest_id: int) -> Optional[BacktestHistoryEntity]:
        """
        根據回測任務 ID 查詢回測歷史紀錄
        
        Args:
            backtest_id: 回測任務 ID
            
        Returns:
            回測歷史紀錄實體，如果不存在則返回 None
        """
        with get_session() as session:
            history_schema = session.query(BacktestHistorySchema).filter_by(
                backtest_id=backtest_id
            ).first()
            
            if history_schema:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=found")
                return self._schema_to_entity(history_schema)
            else:
                logger.db_info(f"Fetch by backtest_id={backtest_id} table={self.table_name} result=not_found")
                return None
    
    def delete(self, backtest_record_id: int) -> bool:
        """
        刪除回測歷史紀錄
        
        Args:
            backtest_record_id: 回測紀錄 ID
            
        Returns:
            True 如果刪除成功，否則為 False
        """
        with get_session() as session:
            try:
                history_schema = session.query(BacktestHistorySchema).filter_by(
                    backtest_record_id=backtest_record_id
                ).first()
                
                if history_schema:
                    session.delete(history_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} backtest_record_id={backtest_record_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} backtest_record_id={backtest_record_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} backtest_record_id={backtest_record_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, backtest_history: BacktestHistoryEntity) -> BacktestHistorySchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            backtest_history: Domain 實體
            
        Returns:
            ORM Schema
        """
        # 將 summary 字典序列化為 JSON 字串
        summary_json = json.dumps(backtest_history.summary)
        
        return BacktestHistorySchema(
            backtest_record_id=backtest_history.backtest_record_id,
            user_id=backtest_history.user_id,
            strategy_id=backtest_history.strategy_id,
            backtest_id=backtest_history.backtest_id,
            summary=summary_json,
            executed_at=backtest_history.executed_at
        )
    
    def _schema_to_entity(self, history_schema: BacktestHistorySchema) -> BacktestHistoryEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            history_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 將 JSON 字串反序列化為 summary 字典
        summary_dict = json.loads(history_schema.summary)
        
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return BacktestHistoryEntity(
            backtest_record_id=history_schema.backtest_record_id,
            user_id=history_schema.user_id,
            strategy_id=history_schema.strategy_id,
            backtest_id=history_schema.backtest_id,
            summary=summary_dict,
            executed_at=history_schema.executed_at
        )
    
    def _update_schema_from_entity(self, history_schema: BacktestHistorySchema, backtest_history: BacktestHistoryEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            history_schema: ORM Schema
            backtest_history: Domain 實體
        """
        # 將 summary 字典序列化為 JSON 字串
        summary_json = json.dumps(backtest_history.summary)
        
        history_schema.user_id = backtest_history.user_id
        history_schema.strategy_id = backtest_history.strategy_id
        history_schema.backtest_id = backtest_history.backtest_id
        history_schema.summary = summary_json
        history_schema.executed_at = backtest_history.executed_at

