"""
sql_alert_log_repository.py - AlertLog Repository 實作
使用 SQLAlchemy 實作 AlertLogRepository 介面
"""

from typing import Optional, List
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.core.db.base import BaseRepository
from src.core.db.connection import get_session
from src.contexts.alert.infra.schema.alert_logs import AlertLogs as AlertLogsSchema
from src.contexts.alert.domain.entities.alert_log import AlertLog as AlertLogEntity
from src.contexts.alert.domain.repositories.alert_log_repository import AlertLogRepository
from src.contexts.alert.domain.entities.value_objects.signal_type import SignalType
from src.core.logger.logger import logger


class SqlAlertLogRepository(BaseRepository[AlertLogsSchema], AlertLogRepository):
    """
    AlertLog Repository 實作
    
    繼承 BaseRepository 和實作 AlertLogRepository 介面
    負責 AlertLog 實體的資料存取
    統一使用 core/db 中的 session
    """
    
    def __init__(self):
        """初始化 AlertLog Repository"""
        super().__init__(AlertLogsSchema)
    
    def find_by_id(self, alert_id: int) -> Optional[AlertLogEntity]:
        """
        根據 ID 查詢警報日誌
        
        Args:
            alert_id: 警報 ID（整數）
            
        Returns:
            警報日誌實體，如果不存在則返回 None
        """
        with get_session() as session:
            alert_schema = session.query(AlertLogsSchema).filter_by(alert_id=alert_id).first()
            
            if alert_schema:
                logger.db_info(f"Fetch by alert_id={alert_id} table={self.table_name} result=found")
                return self._schema_to_entity(alert_schema)
            else:
                logger.db_info(f"Fetch by alert_id={alert_id} table={self.table_name} result=not_found")
                return None
    
    def find_by_monitor_config_id(
        self,
        monitor_config_id: int,
        limit: Optional[int] = None
    ) -> List[AlertLogEntity]:
        """
        根據監督設定 ID 查詢警報日誌列表
        
        Args:
            monitor_config_id: 監督設定 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        with get_session() as session:
            query = session.query(AlertLogsSchema).filter_by(monitor_config_id=monitor_config_id)
            
            if limit:
                query = query.limit(limit)
            
            alert_schemas = query.order_by(AlertLogsSchema.timestamp.desc()).all()
            alerts = [self._schema_to_entity(schema) for schema in alert_schemas]
            
            logger.db_info(f"Query by monitor_config_id={monitor_config_id} table={self.table_name} count={len(alerts)}")
            return alerts
    
    def find_by_strategy_id(
        self,
        strategy_id: int,
        limit: Optional[int] = None
    ) -> List[AlertLogEntity]:
        """
        根據策略 ID 查詢警報日誌列表
        
        Args:
            strategy_id: 策略 ID（整數）
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        with get_session() as session:
            query = session.query(AlertLogsSchema).filter_by(strategy_id=strategy_id)
            
            if limit:
                query = query.limit(limit)
            
            alert_schemas = query.order_by(AlertLogsSchema.timestamp.desc()).all()
            alerts = [self._schema_to_entity(schema) for schema in alert_schemas]
            
            logger.db_info(f"Query by strategy_id={strategy_id} table={self.table_name} count={len(alerts)}")
            return alerts
    
    def find_by_symbol(
        self,
        symbol: str,
        limit: Optional[int] = None
    ) -> List[AlertLogEntity]:
        """
        根據股票代碼查詢警報日誌列表
        
        Args:
            symbol: 股票代碼
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        with get_session() as session:
            query = session.query(AlertLogsSchema).filter_by(symbol=symbol.upper())
            
            if limit:
                query = query.limit(limit)
            
            alert_schemas = query.order_by(AlertLogsSchema.timestamp.desc()).all()
            alerts = [self._schema_to_entity(schema) for schema in alert_schemas]
            
            logger.db_info(f"Query by symbol={symbol} table={self.table_name} count={len(alerts)}")
            return alerts
    
    def find_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime,
        limit: Optional[int] = None
    ) -> List[AlertLogEntity]:
        """
        根據時間範圍查詢警報日誌列表
        
        Args:
            start_time: 開始時間
            end_time: 結束時間
            limit: 查詢數量限制（可選）
            
        Returns:
            警報日誌實體列表
        """
        with get_session() as session:
            query = session.query(AlertLogsSchema).filter(
                AlertLogsSchema.timestamp >= start_time,
                AlertLogsSchema.timestamp <= end_time
            )
            
            if limit:
                query = query.limit(limit)
            
            alert_schemas = query.order_by(AlertLogsSchema.timestamp.desc()).all()
            alerts = [self._schema_to_entity(schema) for schema in alert_schemas]
            
            logger.db_info(f"Query by time_range table={self.table_name} count={len(alerts)}")
            return alerts
    
    def find_all(self, limit: Optional[int] = None) -> List[AlertLogEntity]:
        """
        查詢所有警報日誌
        
        Args:
            limit: 查詢數量限制（可選）
            
        Returns:
            所有警報日誌實體列表
        """
        with get_session() as session:
            query = session.query(AlertLogsSchema)
            
            if limit:
                query = query.limit(limit)
            
            alert_schemas = query.order_by(AlertLogsSchema.timestamp.desc()).all()
            alerts = [self._schema_to_entity(schema) for schema in alert_schemas]
            
            logger.db_info(f"Query all table={self.table_name} count={len(alerts)}")
            return alerts
    
    def save(self, alert_log: AlertLogEntity) -> AlertLogEntity:
        """
        儲存警報日誌（新增或更新）
        
        Args:
            alert_log: 要儲存的警報日誌實體
            
        Returns:
            儲存後的警報日誌實體（包含自動生成的 id）
        """
        with get_session() as session:
            try:
                # 如果 alert_id 為 0 或 None，表示新實體，需要插入
                if alert_log.alert_id == 0 or alert_log.alert_id is None:
                    alert_schema = self._entity_to_schema(alert_log)
                    # 設置 alert_id 為 None，讓資料庫自動生成
                    alert_schema.alert_id = None
                    session.add(alert_schema)
                    session.flush()
                    # 更新實體的 alert_id 為資料庫生成的值
                    alert_log.alert_id = alert_schema.alert_id
                    logger.db_info(f"Insert success table={self.table_name} alert_id={alert_log.alert_id}")
                else:
                    # 嘗試查詢現有警報日誌
                    alert_schema = session.query(AlertLogsSchema).filter_by(alert_id=alert_log.alert_id).first()
                    
                    if alert_schema:
                        # 更新現有警報日誌
                        self._update_schema_from_entity(alert_schema, alert_log)
                        session.flush()
                        logger.db_info(f"Update success table={self.table_name} alert_id={alert_log.alert_id}")
                    else:
                        # 如果不存在但 alert_id 不為 0，則插入（可能是在其他 session 中創建的）
                        alert_schema = self._entity_to_schema(alert_log)
                        session.add(alert_schema)
                        session.flush()
                        logger.db_info(f"Insert success table={self.table_name} alert_id={alert_log.alert_id}")
                
                return alert_log
                
            except IntegrityError as e:
                logger.db_error(f"Save failed table={self.table_name} alert_id={alert_log.alert_id} error={type(e).__name__}")
                raise
    
    def delete(self, alert_id: int) -> bool:
        """
        刪除警報日誌
        
        Args:
            alert_id: 警報 ID（整數）
            
        Returns:
            是否成功刪除
        """
        with get_session() as session:
            try:
                alert_schema = session.query(AlertLogsSchema).filter_by(alert_id=alert_id).first()
                
                if alert_schema:
                    session.delete(alert_schema)
                    session.flush()
                    logger.db_info(f"Delete success table={self.table_name} alert_id={alert_id}")
                    return True
                else:
                    logger.db_info(f"Delete failed table={self.table_name} alert_id={alert_id} result=not_found")
                    return False
                    
            except Exception as e:
                logger.db_error(f"Delete failed table={self.table_name} alert_id={alert_id} error={type(e).__name__}")
                raise
    
    def _entity_to_schema(self, alert_log: AlertLogEntity) -> AlertLogsSchema:
        """
        將 Domain 實體轉換為 ORM Schema
        
        Args:
            alert_log: Domain 實體
            
        Returns:
            ORM Schema
        """
        return AlertLogsSchema(
            alert_id=alert_log.alert_id,
            monitor_config_id=alert_log.monitor_config_id,
            strategy_id=alert_log.strategy_id,
            symbol=alert_log.symbol,
            signal_type=str(alert_log.signal_type),
            timestamp=alert_log.timestamp,
            price=alert_log.price
        )
    
    def _schema_to_entity(self, alert_schema: AlertLogsSchema) -> AlertLogEntity:
        """
        將 ORM Schema 轉換為 Domain 實體
        
        Args:
            alert_schema: ORM Schema
            
        Returns:
            Domain 實體
        """
        # 建立 SignalType 值物件
        signal_type = SignalType.create(alert_schema.signal_type)
        
        # 直接建立實體（不通過 create 方法，因為資料已經驗證過）
        return AlertLogEntity(
            alert_id=alert_schema.alert_id,
            monitor_config_id=alert_schema.monitor_config_id,
            strategy_id=alert_schema.strategy_id,
            symbol=alert_schema.symbol,
            signal_type=signal_type,
            timestamp=alert_schema.timestamp,
            price=alert_schema.price
        )
    
    def _update_schema_from_entity(self, alert_schema: AlertLogsSchema, alert_log: AlertLogEntity) -> None:
        """
        更新 ORM Schema 的資料
        
        Args:
            alert_schema: ORM Schema
            alert_log: Domain 實體
        """
        alert_schema.monitor_config_id = alert_log.monitor_config_id
        alert_schema.strategy_id = alert_log.strategy_id
        alert_schema.symbol = alert_log.symbol
        alert_schema.signal_type = str(alert_log.signal_type)
        alert_schema.timestamp = alert_log.timestamp
        alert_schema.price = alert_log.price

