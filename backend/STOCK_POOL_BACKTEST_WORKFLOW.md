# 股票池回測完整流程

## 概述
這個流程說明如何使用新的股票池回測功能。回測會對股票池中的每個股票進行獨立回測，每個股票使用相同的初始資金和策略，但回測結果分別計算。

---

## 步驟 1: 創建回測資金配置（如果還沒有）

### API 端點
```
POST /api/backtests/capital-configs
```

### 請求頭
```
Authorization: Bearer <JWT_TOKEN>
```

### 請求參數
```json
{
  "name": "保守 10 萬",
  "initial_capital": 100000.0
}
```

### 響應示例
```json
{
  "data": {
    "id": 1,
    "name": "保守 10 萬",
    "initial_capital": 100000.0,
    "created_at": "2024-01-01T10:00:00Z"
  },
  "error": null
}
```

### 說明
- `name`: 資金配置名稱（例如：保守 10 萬、激進 100 萬）
- `initial_capital`: 初始資金（必須 > 0）
- 返回的 `id` 就是 `capital_config_id`，後續步驟會用到
- **注意**：不需要傳遞 `user_id`，系統會自動從 JWT token 中取得

---

## 步驟 2: 創建策略條件（如果還沒有策略）

### 2.1 創建買入條件

#### API 端點
```
POST /api/strategy-language/conditions
```

#### 請求參數（示例：價格高過 60 日 SMA）
```json
{
  "name": "價格高過60日SMA",
  "left_expression": "bar.close",
  "operator": "GT",
  "right_expression": "ind.SMA_60"
}
```

#### 響應示例
```json
{
  "data": {
    "id": 1,
    "name": "價格高過60日SMA",
    "left_expression": "bar.close",
    "operator": "GT",
    "right_expression": "ind.SMA_60"
  },
  "error": null
}
```

**記錄條件 ID**（例如：`condition_id_1 = 1`）

### 2.2 創建賣出條件（賺 15% 賣出）

#### API 端點
```
POST /api/strategy-language/conditions
```

#### 請求參數
```json
{
  "name": "賺15%賣出",
  "left_expression": "bar.close",
  "operator": "GT",
  "right_expression": "trade.last_trade_price*1.15"
}
```

#### 響應示例
```json
{
  "data": {
    "id": 2,
    "name": "賺15%賣出",
    "left_expression": "bar.close",
    "operator": "GT",
    "right_expression": "trade.last_trade_price*1.15"
  },
  "error": null
}
```

**記錄條件 ID**（例如：`condition_id_2 = 2`）

### 2.3 創建賣出條件（賠 19% 賣出）

#### API 端點
```
POST /api/strategy-language/conditions
```

#### 請求參數
```json
{
  "name": "賠19%賣出",
  "left_expression": "bar.close",
  "operator": "LT",
  "right_expression": "trade.last_trade_price*0.81"
}
```

#### 響應示例
```json
{
  "data": {
    "id": 3,
    "name": "賠19%賣出",
    "left_expression": "bar.close",
    "operator": "LT",
    "right_expression": "trade.last_trade_price*0.81"
  },
  "error": null
}
```

**記錄條件 ID**（例如：`condition_id_3 = 3`）

---

## 步驟 3: 創建條件組（Condition Groups）

### 3.1 創建買入條件組

#### API 端點
```
POST /api/strategy-language/condition-groups
```

#### 請求參數
```json
{
  "name": "買入條件組",
  "conditions_logic": "1"
}
```

說明：`1` 是步驟 2.1 創建的買入條件 ID

#### 響應示例
```json
{
  "data": {
    "id": 1,
    "name": "買入條件組",
    "conditions_logic": "1"
  },
  "error": null
}
```

**記錄條件組 ID**（例如：`buy_condition_group_id = 1`）

### 3.2 創建賣出條件組（賺 15% 或 賠 19% 賣出）

#### API 端點
```
POST /api/strategy-language/condition-groups
```

#### 請求參數
```json
{
  "name": "賣出條件組",
  "conditions_logic": "2|3"
}
```

說明：
- `2` 是步驟 2.2 創建的「賺15%賣出」條件 ID
- `3` 是步驟 2.3 創建的「賠19%賣出」條件 ID
- `|` 表示 OR（或）

#### 響應示例
```json
{
  "data": {
    "id": 2,
    "name": "賣出條件組",
    "conditions_logic": "2|3"
  },
  "error": null
}
```

**記錄條件組 ID**（例如：`sell_condition_group_id = 2`）

---

## 步驟 4: 創建策略（Strategy）

### API 端點
```
POST /api/strategy-language/strategies
```

### 請求參數
```json
{
  "name": "SMA60 買入賺15%或賠19%賣出策略",
  "buy_condition_group_id": 1,
  "sell_condition_group_id": 2
}
```

說明：
- `buy_condition_group_id`: 步驟 3.1 創建的買入條件組 ID
- `sell_condition_group_id`: 步驟 3.2 創建的賣出條件組 ID

### 響應示例
```json
{
  "data": {
    "id": 1,
    "name": "SMA60 買入賺15%或賠19%賣出策略",
    "buy_condition_group_id": 1,
    "sell_condition_group_id": 2
  },
  "error": null
}
```

**記錄策略 ID**（例如：`strategy_id = 1`）

---

## 步驟 5: 獲取股票池（或創建用戶股票池）

### 5.1 獲取所有默認股票池（可選）

#### API 端點
```
GET /api/stock-pools/default/all
```

#### 響應示例
```json
{
  "data": {
    "pools": [
      {
        "pool_id": 1,
        "name": "上市股票池"
      },
      {
        "pool_id": 2,
        "name": "上櫃股票池"
      }
    ]
  },
  "error": null
}
```

### 5.2 獲取股票池中的所有 Symbols

#### API 端點
```
GET /api/stock-pools/{pool_id}/symbols?type=default
```

或如果使用用戶股票池：
```
GET /api/stock-pools/{pool_id}/symbols?type=user
Authorization: Bearer <JWT_TOKEN>
```

#### 響應示例
```json
{
  "data": {
    "pool_id": 1,
    "pool_type": "default",
    "symbols": ["AAPL", "MSFT", "GOOGL", "TSLA"]
  },
  "error": null
}
```

**記錄股票池 ID 和類型**（例如：`stock_pool_id = 1`, `stock_pool_type = "default"`）

---

## 步驟 6: 執行股票池回測

### API 端點
```
POST /api/stock-pool-backtest
```

### 請求參數
```json
{
  "capital_config_id": 1,
  "stock_pool_id": 1,
  "stock_pool_type": "default",
  "strategy_id": 1,
  "start_date": "2024-01-01",
  "end_date": "2024-12-31"
}
```

### 參數說明
- `capital_config_id`: 步驟 1 創建的資金配置 ID
- `stock_pool_id`: 步驟 5 的股票池 ID
- `stock_pool_type`: 股票池類型（`"default"` 或 `"user"`）
- `strategy_id`: 步驟 4 創建的策略 ID
- `start_date`: 回測開始日期（格式：YYYY-MM-DD）
- `end_date`: 回測結束日期（格式：YYYY-MM-DD）

### 響應示例
```json
{
  "data": {
    "success": true,
    "initial_capital": 100000.0,
    "results": [
      {
        "symbol": "AAPL",
        "annualized_return": 0.15,
        "total_return": 0.15,
        "max_profit": 5000.0,
        "max_loss": -2000.0,
        "win_rate": 0.6,
        "trade_records": [
          {
            "trade_date": "2024-01-15",
            "action": "BUY",
            "price": 150.0,
            "quantity": 666.67,
            "profit_loss": null
          },
          {
            "trade_date": "2024-02-20",
            "action": "SELL",
            "price": 172.5,
            "quantity": 666.67,
            "profit_loss": 15000.0
          }
        ]
      },
      {
        "symbol": "MSFT",
        "annualized_return": 0.12,
        "total_return": 0.12,
        "max_profit": 3000.0,
        "max_loss": -1500.0,
        "win_rate": 0.55,
        "trade_records": [...]
      }
    ]
  },
  "error": null
}
```

### 響應說明
- `success`: 是否成功
- `initial_capital`: 初始資金
- `results`: 每個股票的回測結果列表
  - `symbol`: 股票代碼
  - `annualized_return`: 年化報酬率
  - `total_return`: 總收益（百分比）
  - `max_profit`: 最大收益（單筆交易）
  - `max_loss`: 最大虧損（單筆交易）
  - `win_rate`: 勝率（0-1之間）
  - `trade_records`: 交易記錄列表

---

## 完整流程摘要

1. **創建資金配置** → 取得 `capital_config_id`
2. **創建策略條件** → 取得 `condition_id_1`, `condition_id_2`, `condition_id_3`
3. **創建條件組** → 取得 `buy_condition_group_id`, `sell_condition_group_id`
4. **創建策略** → 取得 `strategy_id`
5. **獲取股票池** → 取得 `stock_pool_id` 和 `stock_pool_type`
6. **執行回測** → 使用上述所有 ID 調用回測 API

---

## 注意事項

1. **認證要求**：
   - 資金配置相關 API 需要 JWT token
   - 用戶股票池相關 API 需要 JWT token
   - 策略和條件相關 API 需要 JWT token
   - 回測 API 不需要認證（但如果使用用戶股票池，則需要驗證權限）

2. **策略表達式說明**：
   - `bar.close`: 當天收盤價
   - `bar.open`, `bar.high`, `bar.low`, `bar.volume`: 其他 K 線欄位
   - `ind.SMA_60`: SMA60 指標（注意使用下劃線）
   - `trade.last_trade_price`: 上次交易價格
   - `trade.position_size`: 當前持倉數量

3. **條件運算符**：
   - `GT`: 大於 (>)
   - `GTE`: 大於等於 (>=)
   - `LT`: 小於 (<)
   - `LTE`: 小於等於 (<=)
   - `EQ`: 等於 (=)

4. **條件組邏輯**：
   - `&`: AND（與）
   - `|`: OR（或）
   - `!`: NOT（非）
   - `()`: 括號分組
   - 示例：`"(1|2)&3"` 表示（條件1 或 條件2）且 條件3

5. **回測邏輯**：
   - 每個股票獨立回測，使用相同的初始資金
   - 買入時 all in（全部投入）
   - 賣出時全部賣出
   - 每個股票的結果分別計算

