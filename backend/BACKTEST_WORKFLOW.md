# 回测完整流程

## 策略说明
策略逻辑：**價格高過60日SMA 買入；賺15%或賠19% 賣出**。  
現在提供兩種配置方式（可擇一）：
- 推薦：策略規則（strategy-rules）——直接用 expression/operator/side/price_source/order_pct/sell_pct 定義買賣與止盈止損。
- 備選：邏輯樹 + 條件（logic_tree/conditions）——以布林邏輯組合條件；較繁瑣但可用於複雜 AND/OR 結構。

---

## 步骤 1: 初始化使用者資金池

### API端点
```
POST /api/capital-pools/init-jobs
```

### 输入参数
```json
{
  "user_id": 1,
  "initial_capital": 100000.0
}
```

### 响应示例
```json
{
  "data": {
    "pool_id": 1,
    "success": true
  },
  "error": null
}
```

### 说明
- `user_id`: 使用者ID（整數，例如：1）
- `initial_capital`: 初始資金（浮點數，必須 > 0，例如：100000.0）
- 返回的 `pool_id` 需要記錄下來，後續步驟會用到

---

## 步骤 2: 创建策略（或使用现有策略ID）

- 如果 seed 已有策略，可直接用 `strategy_id=1`。
- 若需新建，可用 `/api/strategy-language/strategies/definitions/create` 建一個空殼策略（僅需 name / group_id / root_logic_node_id 等基本欄位），此處不再硬编码策略內容。

示例（簡化占位）：
```json
{
  "strategy": { "id": null, "name": "SMA60 動態規則策略", "group_id": 1, "root_logic_node_id": 1 },
  "groups": [{ "id": null, "name": "技術指標策略", "description": "基於技術指標的策略" }],
  "conditions": [],
  "logic_tree": [{ "id": null, "parent_id": null, "children_ids": [], "condition_id": null }]
}
```

记录 `strategy_id`（回應中的 id）。

---

## 步骤 3: 配置策略规则（BUY / SELL）

使用 `/api/strategy-language/strategy-rules` 設定規則；可多條。以下為「close > SMA60 買入；賺15%或賠19% 賣出」：

### 3.1 買入規則
```
POST /api/strategy-language/strategy-rules
```
```json
{
  "strategy_id": 1,
  "side": "BUY",
  "expression1": "close",
  "operator": ">",
  "expression2": "ind.SMA60",
  "price_source": "close",
  "order_pct": 1.0
}
```

### 3.2 賣出規則（止盈 15%）
```json
{
  "strategy_id": 1,
  "side": "SELL",
  "expression1": "close",
  "operator": ">",
  "expression2": "trade.lastPrice*1.15",
  "price_source": "close",
  "sell_pct": 1.0
}
```

### 3.3 賣出規則（止損 19%）
```json
{
  "strategy_id": 1,
  "side": "SELL",
  "expression1": "close",
  "operator": "<",
  "expression2": "trade.lastPrice*0.81",
  "price_source": "close",
  "sell_pct": 1.0
}
```

可用 `GET /api/strategy-language/strategy-rules/by-strategy/{strategy_id}` 檢查已配置的規則。

---

## 步骤 4: 创建回测任务

### API端点
```
POST /api/backtests/tasks
```

### 输入参数
```json
{
  "strategy_id": 1,
  "user_capital_pool_id": 1,
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "backtest_id": null
}
```

### 响应示例
```json
{
  "data": {
    "backtest_task": {
      "backtest_id": 1,
      "strategy_id": 1,
      "user_capital_pool_id": 1,
      "start_date": "2024-01-01",
      "end_date": "2024-12-31"
    }
  },
  "error": null
}
```

### 说明
- `strategy_id`: 策略ID（整數，使用步驟2獲得的策略ID）
- `user_capital_pool_id`: 使用者資金池ID（整數，使用步驟1獲得的pool_id）
- `start_date`: 回測開始日期（格式：YYYY-MM-DD）
- `end_date`: 回測結束日期（格式：YYYY-MM-DD）
- `backtest_id`: 可選，如果為null則由系統自動生成
- 返回的 `backtest_id` 需要記錄下來，下一步會用到

---

## 步骤 5: 执行回测

### API端点
```
POST /api/backtests/execution-jobs
```

### 输入参数
```json
{
  "backtest_id": 1
}
```

### 响应示例
```json
{
  "data": {
    "success": true
  },
  "error": null
}
```

### 说明
- `backtest_id`: 回測任務ID（整數，使用步驟3獲得的backtest_id）
- 此操作會執行完整的逐K回測流程：
  1. 讀取 BacktestTask
  2. 取得所有active股票的symbols
  3. 初始化 UserCapitalPool 與 StrategyPosition
  4. 逐日對每個symbol評估策略訊號（價格 > 60日SMA → 買入，有持倉且盈利≥15%或虧損≤-19% → 賣出）
  5. 根據訊號執行買入/賣出模擬
  6. 生成 PositionSnapshot（持倉快照）
  7. 生成 TradeRecord（交易記錄）
  8. 生成 EquityCurvePoint（資金曲線點）
  9. 計算 Drawdown 和 WinRate
  10. 保存 BacktestResult（回測結果）

---

## 完整示例流程

假設：
- user_id = 1
- 初始資金 = 100000.0
- 回測期間 = 2024-01-01 到 2024-12-31

### 1. 初始化資金池
```bash
curl -X POST "http://localhost:8000/api/capital-pools/init-jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "initial_capital": 100000.0
  }'
```
**記錄返回的 pool_id（假設為 1）**

### 2. 設定策略規則（假設 strategy_id=1）
```bash
# 買入：close > SMA60
curl -X POST "http://localhost:8000/api/strategy-language/strategy-rules" \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "side": "BUY",
    "expression1": "close",
    "operator": ">",
    "expression2": "ind.SMA60",
    "price_source": "close",
    "order_pct": 1.0
  }'

# 賣出：止盈 15%
curl -X POST "http://localhost:8000/api/strategy-language/strategy-rules" \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "side": "SELL",
    "expression1": "close",
    "operator": ">",
    "expression2": "trade.lastPrice*1.15",
    "price_source": "close",
    "sell_pct": 1.0
  }'

# 賣出：止損 19%
curl -X POST "http://localhost:8000/api/strategy-language/strategy-rules" \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "side": "SELL",
    "expression1": "close",
    "operator": "<",
    "expression2": "trade.lastPrice*0.81",
    "price_source": "close",
    "sell_pct": 1.0
  }'
```

### 3. 創建回測任務（假設使用策略ID=1）
```bash
curl -X POST "http://localhost:8000/api/backtests/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "strategy_id": 1,
    "user_capital_pool_id": 1,
    "start_date": "2024-01-01",
    "end_date": "2024-12-31",
    "backtest_id": null
  }'
```
**記錄返回的 backtest_id（假設為 1）**

### 4. 執行回測
```bash
curl -X POST "http://localhost:8000/api/backtests/execution-jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "backtest_id": 1
  }'
```

---

## 策略逻辑说明

在 `StrategyLanguageAdapter` 中实现的策略逻辑：

**買入條件**：
- 當前價格 > 60日SMA
- 沒有現有持倉（該symbol在該strategy下沒有持倉或持倉數量 <= 0）

**賣出條件**：
- 有現有持倉（該symbol在該strategy下有持倉且數量 > 0）
- 且滿足以下任一條件：
  - 盈利 >= 15%（止盈）：(當前價格 - 平均成本) / 平均成本 >= 0.15
  - 虧損 <= -19%（止損）：(當前價格 - 平均成本) / 平均成本 <= -0.19

---

## 注意事项

1. **策略ID**: 由于策略逻辑是硬编码的，创建回测任务时使用的策略ID主要是作为占位符。实际的策略逻辑在 `StrategyLanguageAdapter.evaluate()` 方法中实现。

2. **数据要求**: 确保数据库中已有足够的K-line数据（至少60天的历史数据用于计算60日SMA）。

3. **执行时间**: 回测执行时间取决于：
   - 回测日期范围的长度
   - active股票的数量
   - 每个交易日的处理时间

4. **结果查询**: 回测执行完成后，可以通过其他API查询：
   - 回测结果（BacktestResult）
   - 交易记录（TradeRecord）
   - 资金曲线（EquityCurvePoint）
   - 持仓快照（PositionSnapshot）

