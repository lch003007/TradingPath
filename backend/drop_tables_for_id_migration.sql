-- 刪除需要重建的表（ID從String改為Integer）
-- 注意：此腳本會刪除所有這些表的資料，請確保已備份重要資料

-- user_portfolio context
DROP TABLE IF EXISTS strategy_positions CASCADE;
DROP TABLE IF EXISTS user_capital_pools CASCADE;

-- backtest context
DROP TABLE IF EXISTS trade_records CASCADE;
DROP TABLE IF EXISTS position_snapshots CASCADE;
DROP TABLE IF EXISTS equity_curve CASCADE;
DROP TABLE IF EXISTS backtest_results CASCADE;
DROP TABLE IF EXISTS backtest_history CASCADE;
DROP TABLE IF EXISTS backtest_tasks CASCADE;

-- strategy_language context
DROP TABLE IF EXISTS logic_tree_nodes CASCADE;
DROP TABLE IF EXISTS strategy_conditions CASCADE;
DROP TABLE IF EXISTS strategies CASCADE;
DROP TABLE IF EXISTS strategy_groups CASCADE;

-- stock_pool context
DROP TABLE IF EXISTS user_stock_pools CASCADE;
DROP TABLE IF EXISTS default_stock_pools CASCADE;

-- screening context
DROP TABLE IF EXISTS stock_selection_results CASCADE;

-- alert context
DROP TABLE IF EXISTS strategy_monitor_tasks CASCADE;
DROP TABLE IF EXISTS alert_logs CASCADE;
DROP TABLE IF EXISTS monitor_configs CASCADE;

-- indicator_engine context (backtest_id改為int)
DROP TABLE IF EXISTS dynamic_fields CASCADE;

