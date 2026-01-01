# 篩選股票 API 詳細執行流程（最新版）

## 假設場景
- **股票數量 (N)**: 4000 個股票（例如：NASDAQ + NYSE，is_active=True）
- **回測日期範圍**: 2024-01-01 到 2024-12-31（約 250 個交易日，D = 250）
- **策略指標**: 例如使用 SMA60（M = 1 個指標）
- **策略條件**: 買入條件組 1 個（含 2 個條件）、賣出條件組 1 個（含 2 個條件）

---

## 完整執行流程

### 階段 1: FilterStocksByBacktestUseCase.execute（初始化階段）

#### 步驟 1.1: 驗證輸入參數
- **執行次數**: 1 次
- **操作**: 
  - 驗證日期範圍（start_date <= end_date）
  - 驗證至少有一個篩選條件（min_annualized_return、min_total_return 或 min_win_rate）
- **耗時**: ~1ms

#### 步驟 1.2: 獲取股票列表
- **執行次數**: 1 次（批量查詢）
- **操作**: 
  - 如果 `use_exchanges=True`: 
    - 調用 `market_data_service.get_universe_by_exchanges(exchanges)`
    - **SQL 查詢**: 1 次
      ```sql
      SELECT symbol FROM stocks 
      WHERE exchange IN ('NASDAQ', 'NYSE') AND is_active = True
      ```
    - 返回約 4000 個股票
  - 如果 `use_exchanges=False`: 
    - 調用 `get_stock_pool_symbols_use_case.execute(stock_pool_id, stock_pool_type)`
    - **SQL 查詢**: 1-2 次（查詢股票池表）
- **耗時**: ~50-200ms

#### 步驟 1.3: 獲取資金池配置
- **執行次數**: 1 次
- **操作**: `capital_config_repository.find_by_id(capital_config_id)`
- **SQL 查詢**: 1 次
- **耗時**: ~5-10ms

#### 步驟 1.4: 調用回測執行（進入 ExecuteStockPoolBacktestUseCase.execute_with_symbols）
- **執行次數**: 1 次
- **傳入參數**: symbols, strategy_id, initial_capital, start_date, end_date, use_integer_shares

---

### 階段 2: ExecuteStockPoolBacktestUseCase.execute_with_symbols（策略準備階段）

#### 步驟 2.1: 獲取策略所需指標列表
- **執行次數**: 1 次
- **操作**: `get_required_indicators_use_case.execute(strategy_id)`
- **內部執行**:
  1. 查詢策略實體: `strategy_repository.find_by_id(strategy_id)` → **1 次 SQL**
  2. 查詢買入條件組: `condition_group_repository.find_by_id(buy_group_id)` → **1 次 SQL**
  3. 查詢賣出條件組: `condition_group_repository.find_by_id(sell_group_id)` → **1 次 SQL**
  4. 解析條件組中的條件 ID（從 conditions_logic 中提取）
  5. 查詢每個條件: `condition_repository.find_by_id(condition_id)` → **C 次 SQL**（C = 條件數量，例如 4 次）
  6. 解析條件表達式中的指標（如 `ind.sma.60`），提取指標列表
- **SQL 查詢總數**: 3 + C 次（例如：3 + 4 = 7 次）
- **耗時**: ~50-100ms
- **輸出**: 指標列表，例如 `['sma.60']`

#### 步驟 2.2: 預查詢策略實體（性能優化）✅
- **執行次數**: 1 次
- **操作**: `strategy_repository.find_by_id(strategy_id)`
- **SQL 查詢**: 1 次（可能在步驟 2.1 中已查詢，可能被緩存）
- **耗時**: ~5-10ms
- **輸出**: `strategy_entity`（包含 buy_condition_group_id, sell_condition_group_id）

#### 步驟 2.3: 預查詢條件組和條件實體（性能優化）✅ **新增優化**
- **執行次數**: 1 次（批量預查詢）
- **操作**:
  1. 收集條件組 ID:
     - 從 `strategy_entity.buy_condition_group_id` 獲取買入條件組 ID
     - 從 `strategy_entity.sell_condition_group_id` 獲取賣出條件組 ID
  2. 預查詢條件組:
     - `condition_group_repository.find_by_id(buy_group_id)` → **1 次 SQL**
     - `condition_group_repository.find_by_id(sell_group_id)` → **1 次 SQL**
     - 存儲到 `condition_groups_cache: Dict[int, ConditionGroup]`
  3. 解析條件 ID:
     - 從每個條件組的 `conditions_logic` 中解析條件 ID（使用正則表達式 `r"(\d+)"`）
     - 例如：logic `"(1&2)|3"` 解析出條件 ID: [1, 2, 3]
  4. 預查詢條件:
     - 對每個條件 ID: `condition_repository.find_by_id(condition_id)` → **C 次 SQL**（例如 4 次）
     - 存儲到 `conditions_cache: Dict[int, Condition]`
- **SQL 查詢總數**: 2 + C 次（例如：2 + 4 = 6 次）
- **耗時**: ~30-60ms
- **輸出**: 
  - `condition_groups_cache: Dict[int, ConditionGroup]`（包含 2 個條件組）
  - `conditions_cache: Dict[int, Condition]`（包含 4 個條件）

#### 步驟 2.4: 計算歷史數據範圍
- **執行次數**: 1 次
- **操作**: 
  - 根據指標的最大 period 計算擴展日期
  - 例如：SMA60 需要往前推 60 * 4 = 240 天
  - `extended_start_date = start_date - timedelta(days=240)`
- **耗時**: ~1ms

#### 步驟 2.5: 批量獲取所有股票的 K 線數據（性能優化）✅
- **執行次數**: **1 次**（批量查詢，關鍵優化點！）
- **操作**: `market_data_service.get_kline_fields_batch_multi_symbols(symbols, extended_start_date, end_date)`
- **SQL 查詢**: **1 次批量查詢**
  ```sql
  SELECT * FROM kline_daily 
  WHERE symbol IN ('AAPL', 'MSFT', ..., 'ZZZZ') 
    AND date >= '2023-05-06'  -- extended_start_date
    AND date <= '2024-12-31'   -- end_date
  ORDER BY symbol, date
  ```
- **返回數據量**: 約 4000 股票 × 490 天 = **1,960,000 筆 K 線數據**
- **耗時**: ~2-5 秒（取決於數據庫性能）
- **輸出**: `kline_data_map_multi: Dict[str, Dict[date, Dict[str, float]]]`

#### 步驟 2.6: 篩選有足夠歷史數據的股票
- **執行次數**: N 次（每個股票檢查一次）
- **操作**: 
  - 檢查每個股票的最早日期是否在允許範圍內（start_date + 15 天）
  - 過濾掉剛上市的股票
- **耗時**: ~10-50ms（純內存操作）
- **輸出**: `valid_symbols: List[str]`（例如：3500 個股票）

---

### 階段 3: 對每個股票執行回測（執行 N 次，這裡 N = 3500）

對於每個股票，執行以下步驟：

#### 步驟 3.1: 準備該股票的 K 線數據
- **執行次數**: N 次
- **操作**: 
  - 從批量獲取的數據中提取該股票的完整 K 線數據（包含歷史數據）
  - 提取回測日期範圍的 K 線數據（start_date 到 end_date）
- **耗時**: ~1ms（字典查找）
- **輸出**: 
  - `symbol_kline_data_full: Dict[date, Dict[str, float]]`（490 天）
  - `symbol_kline_data: Dict[date, Dict[str, float]]`（250 天）

#### 步驟 3.2: 創建指標計算器（每個股票，每個指標）
- **執行次數**: **N × M 次**（3500 股票 × 1 指標 = 3500 次）
- **操作**: `create_indicator_calculator_use_case.execute(symbol, indicator_name, parameters, start_date, end_date, kline_data_map)`
- **內部執行**:
  - 使用預獲取的 K 線數據（**不再查詢數據庫**，關鍵優化！）
  - 預先計算所有日期的指標值（例如：SMA60 計算 250 個交易日）
  - 將計算結果緩存在 `IndicatorCalculator._values_cache` 中
- **SQL 查詢**: **0 次**（使用預獲取的數據）
- **耗時**: 每次 ~5-20ms（純計算，無 I/O）
- **總耗時**: 3500 × 15ms = **52.5 秒**
- **輸出**: `indicator_calculators: Dict[str, IndicatorCalculator]`

#### 步驟 3.3: 回測循環（每個股票，每個交易日）
- **執行次數**: **N × D 次**（3500 股票 × 250 交易日 = **875,000 次**）

對於每個交易日：

##### 步驟 3.3.1: 獲取當日 K 線數據
- **操作**: 從預獲取的 `kline_data_map` 中查找（O(1) 字典查找）
- **耗時**: <1ms
- **輸出**: `bar: Dict[str, float]`（open, high, low, close, volume）

##### 步驟 3.3.2: 獲取當日指標值
- **操作**: 從 `IndicatorCalculator.get_value(date)` 中查找（O(1) 字典查找）
- **執行次數**: M 次（每個指標一次）
- **耗時**: <1ms × M
- **輸出**: `indicators: Dict[str, float]`（例如：`{'sma.60': 123.45}`）

##### 步驟 3.3.3: 評估策略（關鍵步驟！）✅ **已優化**
- **執行次數**: **N × D 次**（875,000 次）
- **操作**: `evaluate_strategy_use_case.execute(evaluate_input, strategy=strategy_entity, condition_groups_cache=..., conditions_cache=...)`

**內部執行流程**:

1. **策略實體**: 使用預查詢的策略實體（**不再查詢數據庫**）✅
   - **SQL 查詢**: 0 次

2. **評估買入條件組**:
   - 調用 `eval_group(buy_condition_group_id)`
   - **條件組查詢**: 使用預查詢的 `condition_groups_cache`（**不再查詢數據庫**）✅
     - **SQL 查詢**: 0 次
   - 解析條件組的 `conditions_logic`，提取條件 ID（例如：[1, 2]）
   - 對每個條件 ID 調用 `eval_condition(condition_id)`:
     - **條件查詢**: 使用預查詢的 `conditions_cache`（**不再查詢數據庫**）✅
       - **SQL 查詢**: 0 次
     - 計算條件表達式:
       - 左表達式: `_evaluate_expression(cond.left_expression, bar, indicators, ...)`
       - 右表達式: `_evaluate_expression(cond.right_expression, bar, indicators, ...)`
       - 比較運算: `left op right`（GT/GTE/LT/LTE/EQ）
     - 存儲結果到 `cond_results[condition_id]`
   - 計算條件組邏輯表達式（例如：`"(1&2)|3"`）
   - 返回買入條件組結果和匹配的條件 ID

3. **評估賣出條件組**:
   - 同樣的流程（使用緩存）✅

4. **決定交易動作**:
   - 如果賣出條件組為真 → SELL
   - 否則如果買入條件組為真 → BUY
   - 否則 → PASS

- **SQL 查詢總數**: **0 次**（所有數據都使用預查詢的緩存）✅
- **耗時**: 每次 ~1-3ms（純計算，無 I/O）
- **總耗時**: 875,000 × 2ms = **1,750 秒 ≈ 29 分鐘**

##### 步驟 3.3.4: 執行交易邏輯
- **操作**: 根據策略決策（BUY/SELL/PASS）更新交易狀態
  - 如果是 BUY 且當前無持倉：計算購買數量，更新 cash 和 position_size
  - 如果是 SELL 且當前有持倉：計算盈虧，更新 cash 和 position_size
- **耗時**: <1ms

##### 步驟 3.3.5: 記錄交易記錄
- **操作**: 如果有交易，添加到 `trade_records` 列表
- **耗時**: <1ms

#### 步驟 3.4: 計算統計結果（每個股票）
- **執行次數**: N 次（3500 次）
- **操作**: 
  - 計算年化報酬率、總收益、最大收益、最大虧損、勝率
  - 基於 `equity_history` 和 `trade_records`
- **耗時**: 每次 ~1-5ms
- **總耗時**: 3500 × 3ms = **10.5 秒**
- **輸出**: `StockBacktestResultDTO`

---

### 階段 4: FilterStocksByBacktestUseCase.execute（篩選符合條件的股票）

#### 步驟 4.1: 根據篩選條件篩選股票
- **執行次數**: N 次（3500 次）
- **操作**: 檢查每個股票的回測結果是否滿足篩選條件
  - 年化報酬率 >= min_annualized_return
  - 總收益 >= min_total_return
  - 勝率 >= min_win_rate
- **耗時**: ~10-50ms（純內存操作）
- **輸出**: `filtered_symbols: List[str]`

---

## SQL 查詢次數統計（優化後）

### 階段 1: 初始化
| 步驟 | 操作 | SQL 查詢次數 |
|------|------|--------------|
| 1.2 | 獲取股票列表 | 1 |
| 1.3 | 獲取資金池配置 | 1 |

### 階段 2: 策略準備
| 步驟 | 操作 | SQL 查詢次數 |
|------|------|--------------|
| 2.1 | 獲取策略所需指標 | 3 + C（例如：7） |
| 2.2 | 預查詢策略實體 | 1（可能被緩存） |
| 2.3 | 預查詢條件組和條件 | 2 + C（例如：6） |
| 2.5 | 批量獲取 K 線數據 | **1**（關鍵優化！） |

### 階段 3: 回測循環（每個股票每個交易日）
| 步驟 | 操作 | SQL 查詢次數（每次） | 總次數 |
|------|------|---------------------|--------|
| 3.2 | 創建指標計算器 | 0（使用預獲取數據） | 0 |
| 3.3.3 | 評估策略 | **0**（使用預查詢緩存）✅ | **0** |

### 總 SQL 查詢次數（優化後）
- **假設場景**: N = 3500, D = 250, C = 4
- **總 SQL 查詢**: 1 + 1 + 7 + 1 + 6 + 1 + 0 = **17 次** ✅
- **優化前**: 約 **3,500,009 次**
- **性能提升**: **減少 99.9995%** 的 SQL 查詢！

---

## 執行時間統計（優化後）

| 階段 | 操作 | 執行次數 | 每次耗時 | 總耗時 |
|------|------|----------|----------|--------|
| 1.2 | 獲取股票列表 | 1 | 100ms | 100ms |
| 1.3 | 獲取資金池配置 | 1 | 5ms | 5ms |
| 2.1 | 獲取策略所需指標 | 1 | 75ms | 75ms |
| 2.2 | 預查詢策略實體 | 1 | 5ms | 5ms |
| 2.3 | 預查詢條件組和條件 | 1 | 45ms | 45ms |
| 2.5 | 批量獲取 K 線數據 | 1 | 3000ms | 3000ms |
| 2.6 | 篩選有效股票 | 4000 | 0.01ms | 40ms |
| 3.2 | 創建指標計算器 | 3500 | 15ms | 52.5秒 |
| 3.3.3 | 評估策略 | 875,000 | 2ms | **29分鐘** |
| 3.4 | 計算統計結果 | 3500 | 3ms | 10.5秒 |
| 4.1 | 篩選符合條件股票 | 3500 | 0.01ms | 35ms |

### 總執行時間（優化後）
- **約 30-35 分鐘**（主要時間在策略評估的計算）
- **優化前**: 約 **2 小時**（主要時間在數據庫查詢）
- **性能提升**: **約 3-4 倍** 的速度提升！

---

## 關鍵優化點總結

### ✅ 已實現的優化

1. **批量獲取 K 線數據**: 
   - 1 次 SQL 查詢獲取所有股票的 K 線數據
   - 避免 N 次重複查詢

2. **預查詢策略實體**: 
   - 回測開始時查詢一次，之後使用緩存
   - 避免 N × D 次重複查詢

3. **預查詢條件組和條件實體**: ✅ **最新優化**
   - 回測開始時批量查詢一次，之後使用緩存
   - 避免 N × D × (2 + C) 次重複查詢（約 350 萬次）

4. **預計算指標值**: 
   - 使用 `IndicatorCalculator` 緩存指標值
   - 避免重複計算

### ⚠️ 注意事項

- **條件的計算結果**（如 `left > right`）無法預先計算，因為依賴每天的 bar、indicators 等動態數據
- **條件和條件組的實體結構**（left_expression, right_expression, operator, conditions_logic）可以預先查詢並緩存
- 當前的優化已經消除了所有重複的數據庫查詢，剩下的主要是計算時間

---

## 總結

通過預查詢和緩存機制，我們成功地：
- **SQL 查詢次數**: 從約 350 萬次減少到 **17 次**（減少 99.9995%）
- **執行時間**: 從約 2 小時降低到 **30-35 分鐘**（提升 3-4 倍速度）
- **主要瓶頸**: 從數據庫 I/O 轉移到 CPU 計算（策略評估和指標計算）

這是目前最優化的實現！

