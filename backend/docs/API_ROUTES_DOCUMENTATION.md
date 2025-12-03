# API Routes 完整文檔

本文檔整理了所有 API 端點的路由、DTO 和簡潔描述。

## 目錄

- [Backtest Context](#backtest-context)
- [Alert Context](#alert-context)
- [User Context](#user-context)
- [User Portfolio Context](#user-portfolio-context)
- [Indicator Engine Context](#indicator-engine-context)
- [Market Data Context](#market-data-context)
- [Screening Context](#screening-context)
- [Stock Pool Context](#stock-pool-context)
- [Strategy Language Context](#strategy-language-context)

---

## Backtest Context

### 1. POST `/backtests/execution-jobs`
- **輸入格式**:
```json
{
  "backtest_id": "backtest-001"
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 執行指定回測任務的逐K回測，依日期範圍逐日對每個股票評估策略訊號並執行交易模擬

### 2. POST `/trade-simulation/buy-jobs`
- **輸入格式**:
```json
{
  "backtest_id": "backtest-001",
  "order": {
    "symbol": "AAPL",
    "price": 150.0,
    "quantity": 10.0,
    "side": "BUY"
  }
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 模擬執行買入動作，包括資金檢查、資金池更新、持倉更新和交易紀錄寫入

### 3. POST `/trade-simulation/sell-jobs`
- **輸入格式**:
```json
{
  "backtest_id": "backtest-001",
  "order": {
    "symbol": "AAPL",
    "price": 160.0,
    "quantity": 10.0,
    "side": "SELL"
  }
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 模擬執行賣出動作，包括持倉檢查、損益計算、資金池更新、持倉更新和交易紀錄寫入

### 4. GET `/positions/daily-states`
- **輸入格式** (Query 參數):
  - `backtest_id`: "backtest-001"
  - `symbol`: "AAPL"
  - `date`: "2024-01-15"
- **輸出格式**:
```json
{
  "state": {
    "backtest_id": "backtest-001",
    "symbol": "AAPL",
    "date": "2024-01-15",
    "quantity": 100.0,
    "avg_price": 150.0,
    "value": 15000.0
  }
}
```
- **描述**: 計算指定回測任務、股票和日期的每日持倉狀態，包括持倉數量、平均成本和市值

### 5. GET `/trades/records`
- **輸入格式** (Query 參數):
  - `backtest_id`: "backtest-001"
- **輸出格式**:
```json
{
  "records": [
    {
      "backtest_id": "backtest-001",
      "symbol": "AAPL",
      "date": "2024-01-15",
      "action": "BUY",
      "price": 150.0,
      "quantity": 10.0,
      "fee": 5.0
    }
  ]
}
```
- **描述**: 取得指定回測任務的所有交易紀錄，依日期排序

### 6. GET `/backtests/statistics`
- **輸入格式** (Query 參數):
  - `backtest_id`: "backtest-001"
- **輸出格式**:
```json
{
  "win_rate": 0.6,
  "max_drawdown": 0.1
}
```
- **描述**: 計算指定回測任務的最大回撤和勝率

### 7. POST `/equity-curves/jobs`
- **輸入格式**:
```json
{
  "backtest_id": "backtest-001"
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 生成指定回測任務的資金曲線，計算每日 equity（現金 + 全持倉市值）

### 8. POST `/backtests/results`
- **輸入格式**:
```json
{
  "backtest_id": "backtest-001",
  "win_rate": 0.6,
  "max_drawdown": 0.1,
  "total_return": 0.15
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 儲存回測結果，包括勝率、最大回撤和總報酬率

### 9. POST `/backtests/histories`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "strategy_id": "strategy-001",
  "backtest_id": "backtest-001",
  "summary": {
    "win_rate": 0.6,
    "max_drawdown": 0.1,
    "total_return": 0.15
  }
}
```
- **輸出格式**:
```json
{
  "backtest_record_id": "backtest-record-001",
  "success": true
}
```
- **描述**: 儲存回測歷史紀錄，包含使用者 ID、策略 ID、回測任務 ID 和回測摘要

### 10. GET `/backtests/histories/detail`
- **輸入格式** (Query 參數):
  - `backtest_record_id`: "backtest-record-001"
- **輸出格式**:
```json
{
  "history": {
    "backtest_record_id": "backtest-record-001",
    "user_id": "user-001",
    "strategy_id": "strategy-001",
    "backtest_id": "backtest-001",
    "summary": {
      "win_rate": 0.6,
      "max_drawdown": 0.1,
      "total_return": 0.15
    },
    "executed_at": "2024-12-31T10:30:00"
  }
}
```
- **描述**: 根據回測紀錄 ID 取得回測歷史紀錄的詳細資訊

---

## Alert Context

### 1. POST `/monitor-configs`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "strategy_id": "strategy-001",
  "symbols": ["AAPL", "MSFT"],
  "stock_pool_id": null,
  "execution_frequency": "0 * * * *"
}
```
- **輸出格式**:
```json
{
  "monitor_config_id": "monitor-config-001",
  "success": true
}
```
- **描述**: 為指定使用者和策略建立新的監督設定，支援使用 symbols 或股票池作為監督來源

### 2. GET `/monitor-configs/detail`
- **輸入格式** (Query 參數):
  - `monitor_config_id`: "monitor-config-001"
- **輸出格式**:
```json
{
  "config": {
    "monitor_config_id": "monitor-config-001",
    "user_id": "user-001",
    "strategy_id": "strategy-001",
    "symbols": ["AAPL", "MSFT"],
    "stock_pool_id": null,
    "snapshot_stock_pool_symbols": [],
    "execution_frequency": "0 * * * *"
  }
}
```
- **描述**: 根據監督設定 ID 取得監督設定的詳細資訊

### 3. PUT `/monitor-configs`
- **輸入格式**:
```json
{
  "monitor_config_id": "monitor-config-001",
  "symbols": ["AAPL", "MSFT", "GOOGL"],
  "stock_pool_id": null,
  "execution_frequency": "0 0 * * *"
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 更新現有監督設定的 symbols、stock_pool_id 或執行頻率

### 4. POST `/strategy-monitoring/execution-jobs`
- **輸入格式**:
```json
{
  "task_id": "task-001"
}
```
- **輸出格式**:
```json
{
  "success": true,
  "alerts_generated": 5
}
```
- **描述**: 執行指定任務的策略監督週期，依監督清單逐一計算 BUY/SELL 訊號並產生警報

### 5. POST `/strategy-monitoring/buy-signal-jobs`
- **輸入格式**:
```json
{
  "strategy_id": "strategy-001",
  "symbol": "AAPL"
}
```
- **輸出格式**:
```json
{
  "signal": {
    "strategy_id": "strategy-001",
    "symbol": "AAPL",
    "signal_type": "BUY",
    "timestamp": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 評估指定策略對特定股票是否產生買入訊號

### 6. POST `/strategy-monitoring/sell-signal-jobs`
- **輸入格式**:
```json
{
  "strategy_id": "strategy-001",
  "symbol": "AAPL"
}
```
- **輸出格式**:
```json
{
  "signal": {
    "strategy_id": "strategy-001",
    "symbol": "AAPL",
    "signal_type": "SELL",
    "timestamp": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 評估指定策略對特定股票是否產生賣出訊號

### 7. POST `/alert-logs/creation-jobs`
- **輸入格式**:
```json
{
  "alert_id": "alert-001",
  "monitor_config_id": "monitor-config-001",
  "strategy_id": "strategy-001",
  "symbol": "AAPL",
  "signal_type": "BUY",
  "timestamp": "2024-01-15T10:30:00",
  "price": 150.50
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 將策略訊號寫入警報日誌，包含價格資訊

### 8. POST `/alerts/notification-jobs`
- **輸入格式**:
```json
{
  "monitor_config_id": "monitor-config-001",
  "strategy_id": "strategy-001",
  "symbol": "AAPL",
  "signal_type": "BUY",
  "message": "價格突破阻力位",
  "price": 150.50
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 推送單筆警報通知給使用者

### 9. POST `/alerts/batch-notification-jobs`
- **輸入格式**:
```json
{
  "notifications": [
    {
      "monitor_config_id": "monitor-config-001",
      "strategy_id": "strategy-001",
      "symbol": "AAPL",
      "signal_type": "BUY",
      "message": "價格突破阻力位",
      "price": 150.50
    },
    {
      "monitor_config_id": "monitor-config-001",
      "strategy_id": "strategy-001",
      "symbol": "MSFT",
      "signal_type": "SELL",
      "message": "價格跌破支撐位",
      "price": 350.25
    }
  ]
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 批次推送多筆警報通知給使用者，減少推送瓶頸

---

## User Context

### 1. POST `/users/register`
- **輸入格式**:
```json
{
  "username": "alice",
  "password": "secure123",
  "email": "alice@example.com"
}
```
- **輸出格式**:
```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com"
}
```
- **描述**: 建立新的使用者帳號

### 2. POST `/users/login`
- **輸入格式**:
```json
{
  "username": "alice",
  "password": "secure123"
}
```
- **輸出格式**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```
- **描述**: 使用使用者名稱和密碼進行登入，成功後返回 JWT token

### 3. GET `/users/me`
- **輸入格式**: 無（從 JWT token 取得）
- **輸出格式**:
```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com",
  "roles": ["user"]
}
```
- **描述**: 根據 JWT token 查詢當前登入使用者的資訊

### 4. GET `/users/{user_id}`
- **輸入格式** (路徑參數):
  - `user_id`: 1
- **輸出格式**:
```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com"
}
```
- **描述**: 根據使用者 ID 查詢特定使用者的基本資訊

### 5. PUT `/users/{user_id}/password`
- **輸入格式**:
```json
{
  "old_password": "secure123",
  "new_password": "newpass456"
}
```
- **輸出格式**:
```json
{
  "message": "Password updated successfully"
}
```
- **描述**: 修改指定使用者的密碼

### 6. PUT `/users/{user_id}/email`
- **輸入格式**:
```json
{
  "new_email": "alice.new@example.com"
}
```
- **輸出格式**:
```json
{
  "id": 1,
  "username": "alice",
  "email": "alice.new@example.com"
}
```
- **描述**: 修改指定使用者的 Email 地址

---

## User Portfolio Context

### 1. POST `/capital-pools/init-jobs`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "initial_capital": 100000.0
}
```
- **輸出格式**:
```json
{
  "pool_id": "pool-001",
  "success": true
}
```
- **描述**: 為指定使用者建立新的資金池，用於策略、回測與監督中共用資金

### 2. POST `/capital-pools/balance-jobs`
- **輸入格式**:
```json
{
  "pool_id": "pool-001",
  "adjust_amount": 50000.0
}
```
- **輸出格式**:
```json
{
  "success": true,
  "available_capital": 150000.0
}
```
- **描述**: 調整使用者資金池的可用資金，支援增加或減少資金

### 3. POST `/strategy-positions/manage-jobs`
- **輸入格式**:
```json
{
  "position_id": null,
  "strategy_id": "strategy-001",
  "user_id": "user-001",
  "symbol": "AAPL",
  "quantity": 100.0,
  "avg_price": 150.0
}
```
- **輸出格式**:
```json
{
  "position": {
    "position_id": "position-001",
    "strategy_id": "strategy-001",
    "user_id": "user-001",
    "symbol": "AAPL",
    "quantity": 100.0,
    "avg_price": 150.0,
    "updated_at": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 建立或更新使用者在某策略下的持倉資料

### 4. GET `/strategy-positions/snapshots`
- **輸入格式** (Query 參數):
  - `strategy_id`: "strategy-001"
  - `user_id`: "user-001"
  - `symbol`: "AAPL"
- **輸出格式**:
```json
{
  "snapshot": {
    "strategy_id": "strategy-001",
    "symbol": "AAPL",
    "quantity": 100.0,
    "avg_price": 150.0,
    "value": 15000.0,
    "fetched_at": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 取得使用者在某策略下的持倉快照，供回測或監督使用

---

## Indicator Engine Context

### 1. POST `/indicator-engine/indicator-computations/technical`
- **輸入格式**:
```json
{
  "symbol": "AAPL",
  "date": "2024-01-15",
  "indicator_name": "SMA",
  "parameters": {
    "period": 20
  }
}
```
- **輸出格式**:
```json
{
  "value": 150.5
}
```
- **描述**: 根據股票代碼、日期、指標名稱和參數計算技術指標（SMA、EMA、RSI 等）

### 2. POST `/indicator-engine/indicator-computations/derived-fields`
- **輸入格式**:
```json
{
  "symbol": "AAPL",
  "date": "2024-01-15",
  "field_name": "price_change_ratio",
  "expression": "close / open - 1"
}
```
- **輸出格式**:
```json
{
  "value": 0.05
}
```
- **描述**: 根據股票代碼、日期、欄位名稱和表達式計算衍生欄位（例如價格變化率）

### 3. POST `/indicator-engine/dynamic-fields/update-jobs`
- **輸入格式**:
```json
{
  "backtest_id": "backtest_001",
  "symbol": "AAPL",
  "date": "2024-01-15"
}
```
- **輸出格式**:
```json
{
  "fields": [
    {
      "id": 0,
      "backtest_id": "backtest_001",
      "symbol": "AAPL",
      "date": "2024-01-15",
      "field_name": "position_size",
      "value": 100.0
    }
  ]
}
```
- **描述**: 根據回測規則計算並更新指定日期的動態欄位（例如部位大小、追蹤止損）

### 4. GET `/indicator-engine/indicator-cache/items`
- **輸入格式** (Query 參數):
  - `symbol`: "AAPL"
  - `date`: "2024-01-15"
  - `indicator_name`: "SMA"
  - `params_hash`: "abc123"
- **輸出格式**:
```json
{
  "cached_value": 150.5
}
```
- **描述**: 根據快取 key 查詢指標快取中的值

---

## Market Data Context

### 1. POST `/market-data/stock-lists/init-jobs`
- **輸入格式**:
```json
{}
```
- **輸出格式**:
```json
{
  "success": true,
  "total_stocks": 100
}
```
- **描述**: 從市場資料來源取得全部股票清單並寫入資料庫

### 2. POST `/market-data/kline-daily/init-jobs`
- **輸入格式**:
```json
{}
```
- **輸出格式**:
```json
{
  "success": true,
  "records_loaded": 1000
}
```
- **描述**: 取得所有股票的歷史 K 線資料並寫入資料庫

### 3. POST `/market-data/fundamentals/init-jobs`
- **輸入格式**:
```json
{}
```
- **輸出格式**:
```json
{
  "success": true,
  "records_loaded": 500
}
```
- **描述**: 取得所有股票的歷史基本面資料並寫入資料庫

### 4. POST `/market-data/kline-daily/sync-jobs`
- **輸入格式**:
```json
{}
```
- **輸出格式**:
```json
{
  "success": true,
  "updated_records": 50
}
```
- **描述**: 同步所有股票的最新 K 線資料（從上次更新日期到今日）

### 5. POST `/market-data/fundamentals/sync-jobs`
- **輸入格式**:
```json
{}
```
- **輸出格式**:
```json
{
  "success": true,
  "updated_records": 30
}
```
- **描述**: 同步所有股票的最新基本面資料

### 6. GET `/market-data/stocks/deltas`
- **輸入格式**: 無參數
- **輸出格式**:
```json
{
  "new_symbols": ["AAPL", "GOOGL", "MSFT"]
}
```
- **描述**: 比較市場上的股票清單與本地資料庫，找出新增的股票

### 7. POST `/market-data/stocks/backfill-jobs`
- **輸入格式**:
```json
{
  "symbols": ["AAPL", "GOOGL"]
}
```
- **輸出格式**:
```json
{
  "success": true,
  "kline_records": 500,
  "fundamental_records": 100
}
```
- **描述**: 為新增的股票回填歷史 K 線和基本面資料

---

## Screening Context

### 1. POST `/stock-selections/quick-jobs`
- **輸入格式**:
```json
{
  "filters": {
    "min_price": 10.0,
    "max_price": 100.0,
    "min_volume": 1000000,
    "sector": "Technology"
  }
}
```
- **輸出格式**:
```json
{
  "symbols": ["AAPL", "MSFT", "GOOGL"]
}
```
- **描述**: 根據篩選條件執行快速選股，返回符合條件的股票代碼列表

### 2. POST `/stock-selections/strategy-jobs`
- **輸入格式**:
```json
{
  "strategy_id": "strategy-001",
  "parameters": {
    "min_score": 0.7,
    "max_positions": 10,
    "risk_level": "medium"
  }
}
```
- **輸出格式**:
```json
{
  "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN"]
}
```
- **描述**: 根據策略 ID 和參數執行策略選股，返回符合策略條件的股票代碼列表

### 3. POST `/user-stock-pools/apply-jobs`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "pool_id": "pool-001",
  "symbols": ["AAPL", "MSFT", "GOOGL"],
  "mode": "INTERSECTION"
}
```
- **輸出格式**:
```json
{
  "symbols": ["AAPL", "MSFT"]
}
```
- **描述**: 套用使用者股票池策略到選股結果，支援交集、過濾、優先三種模式

### 4. POST `/stock-selections/generation-jobs`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "type": "QUICK",
  "symbols": ["AAPL", "MSFT", "GOOGL"]
}
```
- **輸出格式**:
```json
{
  "selection_result": {
    "selection_id": "selection-001",
    "user_id": "user-001",
    "type": "QUICK",
    "symbols": ["AAPL", "MSFT", "GOOGL"],
    "generated_at": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 生成選股結果實體（不存庫），用於後續處理或儲存

### 5. POST `/stock-selections/records`
- **輸入格式**:
```json
{
  "selection_id": "selection-001",
  "user_id": "user-001",
  "type": "QUICK",
  "symbols": ["AAPL", "MSFT", "GOOGL"]
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 將選股結果儲存到資料庫，用於歷史查詢和分析

### 6. GET `/stock-selections/records/detail`
- **輸入格式** (Query 參數):
  - `selection_id`: "selection-001"
- **輸出格式**:
```json
{
  "record": {
    "selection_id": "selection-001",
    "user_id": "user-001",
    "type": "QUICK",
    "symbols": ["AAPL", "MSFT", "GOOGL"],
    "generated_at": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 根據選股結果 ID 取得選股記錄的詳細資訊

### 7. GET `/stock-selections/records/history`
- **輸入格式** (Query 參數):
  - `user_id`: "user-001"
- **輸出格式**:
```json
{
  "records": [
    {
      "selection_id": "selection-001",
      "user_id": "user-001",
      "type": "QUICK",
      "symbols": ["AAPL", "MSFT", "GOOGL"],
      "generated_at": "2024-01-15T10:30:00"
    }
  ]
}
```
- **描述**: 取得指定使用者的所有選股記錄，按生成時間倒序排列

---

## Stock Pool Context

### 1. GET `/stock-pools/default`
- **輸入格式** (Query 參數):
  - `pool_id`: "default-pool-001"
- **輸出格式**:
```json
{
  "pool": {
    "pool_id": "default-pool-001",
    "name": "上市股票池",
    "symbols": ["AAPL", "MSFT", "GOOGL"]
  }
}
```
- **描述**: 根據股票池 ID 取得預設股票池的詳細資訊

### 2. POST `/stock-pools/user/create-jobs`
- **輸入格式**:
```json
{
  "user_id": "user-001",
  "name": "我的關注股票",
  "symbols": ["AAPL", "MSFT", "GOOGL"]
}
```
- **輸出格式**:
```json
{
  "pool_id": "user-pool-001",
  "success": true
}
```
- **描述**: 為指定使用者建立新的自訂股票池

### 3. POST `/stock-pools/user/update-jobs`
- **輸入格式**:
```json
{
  "pool_id": "user-pool-001",
  "user_id": "user-001",
  "name": "更新後的股票池名稱",
  "symbols": ["AAPL", "MSFT", "GOOGL", "AMZN"]
}
```
- **輸出格式**:
```json
{
  "success": true,
  "updated_at": "2024-01-15T10:30:00"
}
```
- **描述**: 更新指定使用者的股票池資訊（名稱或股票代碼列表）

### 4. POST `/stock-pools/user/delete-jobs`
- **輸入格式**:
```json
{
  "pool_id": "user-pool-001",
  "user_id": "user-001"
}
```
- **輸出格式**:
```json
{
  "success": true
}
```
- **描述**: 刪除指定使用者的股票池

### 5. GET `/stock-pools/snapshots`
- **輸入格式** (Query 參數):
  - `pool_id`: "default-pool-001"
  - `type`: "default"
  - `user_id`: null (當 type 為 "user" 時需要)
- **輸出格式**:
```json
{
  "snapshot": {
    "pool_id": "default-pool-001",
    "name": "上市股票池",
    "symbols": ["AAPL", "MSFT", "GOOGL"],
    "fetched_at": "2024-01-15T10:30:00"
  }
}
```
- **描述**: 取得指定股票池的快照資訊，支援預設股票池和使用者股票池

---

## Strategy Language Context

### 1. POST `/strategy-language/strategies/logic-trees`
- **輸入格式**:
```json
{
  "strategy_id": "strategy-001",
  "logic_tree": [
    {
      "id": "node-001",
      "parent_id": null,
      "children_ids": ["node-002", "node-003"],
      "condition_id": null
    }
  ]
}
```
- **輸出格式**:
```json
{
  "success": true,
  "root_logic_node_id": "node-001"
}
```
- **描述**: 根據策略 ID 和邏輯樹結構建立策略邏輯樹，包含邏輯節點和條件關聯

### 2. POST `/strategy-language/strategy-groups`
- **輸入格式**:
```json
{
  "group_id": "group-001",
  "group_name": "趨勢追蹤策略",
  "conditions": [
    {
      "strategy_id": "strategy-001",
      "operator_code": "GT",
      "left_type": "INDICATOR",
      "left_value": "SMA(20)",
      "right_type": "CONSTANT",
      "right_value": "100",
      "logic_node_id": "node-001"
    }
  ]
}
```
- **輸出格式**:
```json
{
  "success": true,
  "updated_group_id": "group-001"
}
```
- **描述**: 新增或更新策略群組及其關聯的策略條件

### 3. POST `/strategy-language/strategy-operators/parsed-results`
- **輸入格式**:
```json
{
  "operator_str": "GT"
}
```
- **輸出格式**:
```json
{
  "operator": {
    "code": "GT",
    "symbol": ">",
    "description": "大於"
  }
}
```
- **描述**: 解析運算子字串並返回標準化的運算子物件

### 4. POST `/strategy-language/strategy-operands/resolutions`
- **輸入格式**:
```json
{
  "operand_str": "SMA(20)"
}
```
- **輸出格式**:
```json
{
  "operand": {
    "type": "INDICATOR",
    "value": "SMA(20)"
  }
}
```
- **描述**: 解析運算元字串並返回標準化的運算元物件

### 5. GET `/strategy-language/strategies/{strategy_id}/validation`
- **輸入格式** (路徑參數):
  - `strategy_id`: "strategy-001"
- **輸出格式**:
```json
{
  "is_valid": true,
  "message": "策略完整性驗證通過"
}
```
- **描述**: 驗證策略定義的完整性，包括邏輯樹結構、條件關聯等

### 6. POST `/strategy-language/strategy-conditions/results`
- **輸入格式**:
```json
{
  "condition_id": "condition-001",
  "symbol": "AAPL"
}
```
- **輸出格式**:
```json
{
  "result": true
}
```
- **描述**: 根據條件 ID 和股票代碼評估策略條件的真假值

### 7. POST `/strategy-language/strategies/definitions/create`
- **輸入格式**:
```json
{
  "strategy": {
    "name": "Golden Cross Strategy",
    "group_id": "group-001"
  },
  "groups": [
    {
      "name": "趨勢追蹤策略",
      "description": "基於趨勢的交易策略"
    }
  ],
  "conditions": [],
  "logic_tree": []
}
```
- **輸出格式**:
```json
{
  "strategy_id": "strategy-001",
  "success": true
}
```
- **描述**: 建立完整的策略定義，包括策略、群組、條件和邏輯樹

### 8. POST `/strategy-language/strategies/definitions/update`
- **輸入格式**:
```json
{
  "strategy": {
    "id": "strategy-001",
    "name": "Updated Golden Cross Strategy",
    "group_id": "group-001"
  },
  "groups": [],
  "conditions": [],
  "logic_tree": []
}
```
- **輸出格式**:
```json
{
  "strategy_id": "strategy-001",
  "success": true
}
```
- **描述**: 更新現有策略的完整定義，包括策略、群組、條件和邏輯樹

### 9. GET `/strategy-language/strategies/definitions/detail`
- **輸入格式** (Query 參數):
  - `strategy_id`: "strategy-001"
- **輸出格式**:
```json
{
  "strategy": {
    "id": "strategy-001",
    "name": "Golden Cross Strategy",
    "group_id": "group-001",
    "root_logic_node_id": "node-001"
  },
  "groups": [
    {
      "id": "group-001",
      "name": "趨勢追蹤策略",
      "description": "基於趨勢的交易策略"
    }
  ],
  "conditions": [],
  "logic_tree": []
}
```
- **描述**: 根據策略 ID 取得完整的策略定義，包括策略、群組、條件和邏輯樹

---

## 統計資訊

- **總端點數**: 60
- **Backtest Context**: 10 個端點
- **Alert Context**: 9 個端點
- **User Context**: 6 個端點
- **User Portfolio Context**: 4 個端點
- **Indicator Engine Context**: 4 個端點
- **Market Data Context**: 7 個端點
- **Screening Context**: 7 個端點
- **Stock Pool Context**: 5 個端點
- **Strategy Language Context**: 9 個端點

---

## 備註

- 所有 API 回應格式統一為：`{"data": {...}, "error": null}`（成功）或 `{"data": null, "error": {...}}`（失敗）
- 所有 API 都使用 `@handle_api_errors` 裝飾器進行統一錯誤處理
- 所有 API 都使用 `api_response_with_logging` 進行回應包裝
- Swagger 文檔由 `shared/api` 統一生成和管理

