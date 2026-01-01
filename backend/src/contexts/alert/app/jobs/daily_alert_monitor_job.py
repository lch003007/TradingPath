"""
daily_alert_monitor_job.py - 每日17:00監控排程
預設：啟動時若已超過17:00立即執行一次，之後每日17:00觸發。
執行後會更新 StrategyMonitorTask.last_executed_at，避免重啟重複提醒。
"""

import threading
import time
from datetime import datetime, time as dtime, date
from typing import Optional

from src.contexts.alert.infra.repositories.sql_strategy_monitor_task_repository import SqlStrategyMonitorTaskRepository
from src.contexts.alert.infra.repositories.sql_monitor_config_repository import SqlMonitorConfigRepository
from src.contexts.alert.infra.repositories.sql_alert_log_repository import SqlAlertLogRepository
from src.contexts.alert.infra.adapters.strategy_evaluation_adapter import AlertStrategyEvaluationAdapter
from src.contexts.alert.infra.adapters.market_data_adapter import AlertMarketDataAdapter
from src.contexts.alert.app.services.use_cases.execute_strategy_monitoring_cycle_use_case import ExecuteStrategyMonitoringCycleUseCase
from src.contexts.alert.app.services.use_cases.write_alert_log_use_case import WriteAlertLogUseCase
from src.contexts.alert.app.services.use_cases.batch_push_alert_notification_use_case import BatchPushAlertNotificationUseCase
from src.core.logger.logger import logger


class DailyAlertMonitorJob:
    def __init__(self):
        self._scheduler_thread: Optional[threading.Thread] = None
        self._stop = False
        self._update_flag = False
        self._last_run_date: Optional[date] = None

        # deps
        self.strategy_monitor_task_repository = SqlStrategyMonitorTaskRepository()
        self.monitor_config_repository = SqlMonitorConfigRepository()
        self.alert_log_repository = SqlAlertLogRepository()
        self.market_data_service = AlertMarketDataAdapter()
        self.strategy_evaluation_service = AlertStrategyEvaluationAdapter()
        self.write_alert_log_use_case = WriteAlertLogUseCase(self.alert_log_repository)
        self.batch_push_alert_notification_use_case = BatchPushAlertNotificationUseCase(notification_service=None)
        self.execute_cycle_use_case = ExecuteStrategyMonitoringCycleUseCase(
            strategy_monitor_task_repository=self.strategy_monitor_task_repository,
            monitor_config_repository=self.monitor_config_repository,
            strategy_evaluation_service=self.strategy_evaluation_service,
            write_alert_log_use_case=self.write_alert_log_use_case,
            batch_push_alert_notification_use_case=self.batch_push_alert_notification_use_case,
            market_data_service=self.market_data_service,
        )

    def start(self):
        # 初始旗標：若已過17:00，立即執行
        now = datetime.now()
        if now.time() >= dtime(hour=17, minute=0):
            self._update_flag = True
        self._scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self._scheduler_thread.start()
        logger.info("DailyAlertMonitorJob started.")

    def stop(self):
        self._stop = True
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            self._scheduler_thread.join(timeout=1.0)

    def _scheduler_loop(self):
        while not self._stop:
            try:
                now = datetime.now()
                today = now.date()
                five_pm = dtime(hour=17, minute=0)

                # 每天17:00設旗標
                if now.time() >= five_pm and self._last_run_date != today:
                    self._update_flag = True

                if self._update_flag:
                    self._update_flag = False
                    self._run_all_tasks()
                    self._last_run_date = today
            except Exception as e:
                logger.error(f"DailyAlertMonitorJob loop error: {e}")

            time.sleep(60)

    def _run_all_tasks(self):
        tasks = self.strategy_monitor_task_repository.find_all()
        logger.info(f"DailyAlertMonitorJob - 執行監控任務 count={len(tasks)}")
        for task in tasks:
            try:
                from src.contexts.alert.app.dtos.execute_strategy_monitoring_cycle_dto import ExecuteStrategyMonitoringCycleInputDTO
                input_dto = ExecuteStrategyMonitoringCycleInputDTO(task_id=task.task_id)
                self.execute_cycle_use_case.execute(input_dto)

                # 更新 last_executed_at，避免重啟重複
                task.mark_executed()
                self.strategy_monitor_task_repository.save(task)
            except Exception as e:
                logger.warn(f"DailyAlertMonitorJob - 任務 task_id={task.task_id} 執行失敗: {e}")

