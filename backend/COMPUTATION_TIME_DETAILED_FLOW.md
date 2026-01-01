# 計算時間詳細流程分析

## 假設場景
- **股票數量 (N)**: 3500 個股票（篩選後的有效股票）
- **回測日期範圍**: 2024-01-01 到 2024-12-31（約 250 個交易日，D = 250）
- **指標數量 (M)**: 1 個（例如：SMA60）
- **指標計算所需的歷史數據**: 60 筆 K 線（period = 60）
- **條件組數量**: 2 個（買入條件組、賣出條件組）
- **條件數量 (C)**: 4 個（每個條件組 2 個條件）

---

## 階段 1: 指標計算（每個股票，每個指標）

### 步驟 1.1: 創建指標計算器（IndicatorCalculator 初始化）

**執行位置**: `_backtest_single_stock` → `CreateIndicatorCalculatorUseCase.execute`

**執行次數**: **N × M = 3500 × 1 = 3500 次**

**計算流程**:

1. **排序 K 線數據日期** (約 0.1ms)
   - 對 `kline_data_map` 的所有日期進行排序
   - 假設有 490 天（回測 250 天 + 歷史 240 天），排序 490 個日期
   - 時間複雜度: O(n log n)，n = 490
   - **耗時**: ~0.1ms

2. **預計算所有日期的指標值** (`_calculate_all_values`)
   - 對每個日期調用 `_calculate_value_for_date`
   - 只計算 `start_date` 到 `end_date` 範圍內的日期（250 個交易日）
   - **執行次數**: 250 次（每個股票）

#### 步驟 1.1.1: `_calculate_value_for_date`（每個日期）

**執行次數**: **N × M × D = 3500 × 1 × 250 = 875,000 次**

**計算步驟**:

1. **篩選可用日期** (約 0.05ms)
   ```python
   available_dates = [d for d in self.sorted_dates if d <= target_date]
   ```
   - 從已排序的日期列表中篩選 <= target_date 的日期
   - 時間複雜度: O(n)，n = 490（但由於已排序，可以使用二分查找優化到 O(log n)）
   - 實際實現是線性遍歷，**耗時**: ~0.05ms

2. **檢查數據充足性** (約 0.01ms)
   ```python
   if len(available_dates) < required_count:
       raise IndicatorCalculationError(...)
   ```
   - 簡單的長度比較
   - **耗時**: ~0.01ms

3. **選取最後 N 筆數據** (約 0.02ms)
   ```python
   selected_dates = available_dates[-required_count:]
   ```
   - 切片操作，**耗時**: ~0.02ms

4. **提取收盤價列表** (約 0.05ms)
   ```python
   closes = [self.kline_data_map[d]["close"] for d in selected_dates]
   ```
   - 字典查找 × required_count 次（例如：60 次）
   - 時間複雜度: O(period)
   - **耗時**: ~0.05ms（當 period = 60 時）

5. **計算指標值**（根據指標類型）

   **A. SMA（簡單移動平均線）** (約 0.03ms)
   ```python
   return sum(closes) / len(closes)
   ```
   - 求和: O(period)，period = 60
   - 除法: O(1)
   - **總耗時**: ~0.03ms
   - **計算複雜度**: O(period)

   **B. EMA（指數移動平均線）** (約 0.05ms)
   ```python
   alpha = 2.0 / (period + 1)
   ema = closes[0]
   for close in closes[1:]:
       ema = alpha * close + (1 - alpha) * ema
   return ema
   ```
   - 循環: period - 1 次（例如：59 次）
   - 每次循環: 2 次乘法、1 次加法
   - **總耗時**: ~0.05ms
   - **計算複雜度**: O(period)

   **C. RSI（相對強弱指標）** (約 0.08ms)
   ```python
   gains = []
   losses = []
   for i in range(1, len(closes)):
       change = closes[i] - closes[i-1]
       if change > 0:
           gains.append(change)
           losses.append(0)
       else:
           gains.append(0)
           losses.append(abs(change))
   
   avg_gain = sum(gains) / len(gains) if gains else 0
   avg_loss = sum(losses) / len(losses) if losses else 0
   
   if avg_loss == 0:
       return 100.0
   
   rs = avg_gain / avg_loss
   rsi = 100 - (100 / (1 + rs))
   return rsi
   ```
   - 計算變化: period 次（例如：60 次）
   - 求和: period 次
   - **總耗時**: ~0.08ms
   - **計算複雜度**: O(period)

**單次 `_calculate_value_for_date` 總耗時**:
- SMA: 0.05 + 0.01 + 0.02 + 0.05 + 0.03 = **~0.16ms**
- EMA: 0.05 + 0.01 + 0.02 + 0.05 + 0.05 = **~0.18ms**
- RSI: 0.05 + 0.01 + 0.02 + 0.05 + 0.08 = **~0.21ms**

**假設使用 SMA60**，單次計算約 **0.16ms**

#### 步驟 1.1.2: 預計算所有日期的指標值（每個股票）

**執行次數**: 每個股票執行 D 次（250 次）

**總耗時**（每個股票）:
- 排序日期: 0.1ms
- 250 次計算: 250 × 0.16ms = 40ms
- **總計**: ~40.1ms

**所有股票的指標計算總耗時**:
- 3500 股票 × 40.1ms = **140,350ms ≈ 140 秒 ≈ 2.3 分鐘**

---

## 階段 2: 策略評估（每個股票，每個交易日）

**執行位置**: `_backtest_single_stock` → `EvaluateStrategyV2UseCase.execute`

**執行次數**: **N × D = 3500 × 250 = 875,000 次**

### 步驟 2.1: 獲取當日指標值（從緩存）

**執行次數**: **N × D × M = 3500 × 250 × 1 = 875,000 次**

**計算流程**:
```python
indicators: Dict[str, float] = {}
for ind_name in required_indicators.indicators:
    if ind_name in indicator_calculators:
        calculator = indicator_calculators[ind_name]
        indicator_value = calculator.get_value(current_date)
        if indicator_value is not None:
            indicators[ind_name] = indicator_value
```

**操作**:
- 字典查找: `indicator_calculators[ind_name]` → O(1)
- 字典查找: `calculator._values_cache.get(current_date)` → O(1)

**單次耗時**: ~0.001ms（純內存操作）

**總耗時**: 875,000 × 0.001ms = **875ms ≈ 0.9 秒**

---

### 步驟 2.2: 評估買入條件組

**執行次數**: **N × D = 3500 × 250 = 875,000 次**

#### 步驟 2.2.1: 獲取條件組實體（從緩存）

**操作**: 
```python
if condition_groups_cache and group_id in condition_groups_cache:
    group = condition_groups_cache[group_id]
```

**耗時**: ~0.001ms（字典查找，O(1)）

#### 步驟 2.2.2: 解析條件組邏輯，提取條件 ID

**操作**:
```python
ids = [int(x) for x in re.findall(r"(\d+)", group.conditions_logic)]
```

**假設邏輯**: `"(1&2)|3"`

**計算步驟**:
- 正則表達式匹配: 提取數字 `["1", "2", "3"]`
- 類型轉換: `[1, 2, 3]`

**耗時**: ~0.02ms

#### 步驟 2.2.3: 評估每個條件（`eval_condition`）

**執行次數**: **N × D × C_buy = 3500 × 250 × 2 = 1,750,000 次**（假設買入條件組有 2 個條件）

**計算流程**:

1. **獲取條件實體（從緩存）** (約 0.001ms)
   ```python
   if conditions_cache and condition_id in conditions_cache:
       cond = conditions_cache[condition_id]
   ```
   - 字典查找，O(1)
   - **耗時**: ~0.001ms

2. **計算左表達式** (`_evaluate_expression`)

   **執行次數**: **N × D × C × 2 = 3500 × 250 × 4 × 2 = 7,000,000 次**（左右表達式各一次）

   **計算步驟**:

   **A. 構建變量字典** (約 0.01ms)
   ```python
   variables = {"bar": bar, "ind": {}, "trade": {}}
   ```
   - 創建字典結構
   - **耗時**: ~0.01ms

   **B. 填充指標變量** (約 0.02ms)
   ```python
   for m in re.findall(r"ind\.([A-Za-z0-9\._]+)", expr):
       # 查找指標值...
       variables["ind"][m] = val
   ```
   - 正則表達式匹配（假設表達式中有 1 個指標引用）
   - 字典查找指標值（從 `indicators` 字典）
   - **耗時**: ~0.02ms

   **C. 解析表達式 AST** (約 0.05ms)
   ```python
   tree = ast.parse(expr, mode="eval")
   ```
   - 解析表達式字符串為 AST（例如：`"bar.close"` → AST 節點）
   - **耗時**: ~0.05ms

   **D. 遞歸求值 AST** (`_SafeEvaluator.visit`) (約 0.02ms)

   假設表達式: `"bar.close"`

   - 訪問 `Attribute` 節點
   - 訪問 `Name` 節點 ("bar")
   - 從 `variables["bar"]` 獲取值（字典）
   - 訪問屬性 "close"（字典查找）
   - 返回 `bar["close"]`

   **耗時**: ~0.02ms

   假設表達式: `"ind.sma.60"`

   - 訪問 `Attribute` 節點（嵌套）
   - 訪問 `Name` 節點 ("ind")
   - 從 `variables["ind"]` 獲取值（字典）
   - 訪問屬性 "sma.60"（字典查找）
   - 返回指標值

   **耗時**: ~0.02ms

   假設表達式: `"trade.last_trade_price * 0.81"`

   - 訪問 `BinOp` 節點（乘法）
   - 遞歸訪問左節點: `"trade.last_trade_price"` → ~0.02ms
   - 遞歸訪問右節點: `0.81` → ~0.001ms
   - 執行乘法運算 → ~0.001ms

   **總耗時**: ~0.03ms

   假設表達式: `"bar.close > ind.sma.60"`

   - 這會在條件評估階段計算，不在表達式求值階段

   **單次 `_evaluate_expression` 耗時**:
   - 簡單表達式（如 `"bar.close"`）: 0.01 + 0.02 + 0.05 + 0.02 = **~0.10ms**
   - 複雜表達式（如 `"trade.last_trade_price * 0.81"`）: 0.01 + 0.02 + 0.05 + 0.03 = **~0.11ms**

   **平均耗時**: ~0.10ms

3. **計算右表達式** (`_evaluate_expression`)

   同樣的流程，**耗時**: ~0.10ms

4. **比較運算** (約 0.001ms)
   ```python
   if op == "GT":
       ok = left > right
   elif op == "LT":
       ok = left < right
   # ...
   ```
   - 簡單的數值比較
   - **耗時**: ~0.001ms

**單次條件評估總耗時**:
- 獲取條件: 0.001ms
- 計算左表達式: 0.10ms
- 計算右表達式: 0.10ms
- 比較運算: 0.001ms
- **總計**: ~0.202ms

**所有條件評估總耗時**:
- 買入條件: 1,750,000 × 0.202ms = **353,500ms ≈ 354 秒 ≈ 5.9 分鐘**
- 賣出條件: 1,750,000 × 0.202ms = **353,500ms ≈ 354 秒 ≈ 5.9 分鐘**
- **條件評估總計**: ~708 秒 ≈ **11.8 分鐘**

#### 步驟 2.2.4: 計算條件組邏輯表達式 (`_eval_condition_logic`)

**執行次數**: **N × D × 2 = 3500 × 250 × 2 = 1,750,000 次**（買入和賣出條件組各一次）

**計算流程**:

假設邏輯: `"(1&2)|3"`

1. **Tokenize（詞法分析）** (約 0.02ms)
   ```python
   tokens = [t for t in re.split(r"(\d+|[&|()!])", logic.replace(" ", "")) if t]
   ```
   - 分割字符串，提取數字和運算符
   - 結果: `["(", "1", "&", "2", ")", "|", "3"]`
   - **耗時**: ~0.02ms

2. **Shunting-yard 算法轉換為後綴表達式** (約 0.05ms)
   - 將中綴表達式轉換為後綴表達式
   - 結果: `["1", "2", "&", "3", "|"]`
   - **耗時**: ~0.05ms（假設表達式長度為 7 個 token）

3. **後綴表達式求值** (約 0.03ms)
   - 使用棧計算後綴表達式
   - 每次從 `cond_results` 字典中查找條件結果（O(1)）
   - **耗時**: ~0.03ms

**單次條件組邏輯計算耗時**: 0.02 + 0.05 + 0.03 = **~0.10ms**

**所有條件組邏輯計算總耗時**: 1,750,000 × 0.10ms = **175,000ms ≈ 175 秒 ≈ 2.9 分鐘**

---

### 步驟 2.3: 決定交易動作

**執行次數**: **N × D = 3500 × 250 = 875,000 次**

**計算流程**:
```python
decision = "PASS"
if sell_ok:
    decision = "SELL"
elif buy_ok:
    decision = "BUY"
```

**耗時**: ~0.001ms（簡單的條件判斷）

**總耗時**: 875,000 × 0.001ms = **875ms ≈ 0.9 秒**

---

### 步驟 2.4: 執行交易邏輯（如果有交易）

**執行次數**: 假設約 **N × D × 0.1 = 87,500 次**（假設 10% 的交易日有交易）

**計算流程**:

1. **計算購買數量** (約 0.01ms)
   ```python
   quantity = (trade_cash * position_ratio) / exec_price
   if use_integer_shares:
       quantity = int(quantity)
   ```
   - 乘法、除法、取整
   - **耗時**: ~0.01ms

2. **更新交易狀態** (約 0.01ms)
   ```python
   trade_cash -= cost
   trade_position_size += quantity
   ```
   - 簡單的數值運算
   - **耗時**: ~0.01ms

**單次交易邏輯耗時**: ~0.02ms

**總耗時**: 87,500 × 0.02ms = **1,750ms ≈ 1.8 秒**

---

### 步驟 2.5: 計算當日市值

**執行次數**: **N × D = 3500 × 250 = 875,000 次**

**計算流程**:
```python
current_equity = trade_cash + (trade_position_size * current_price if trade_position_size > 0 else 0)
equity_history.append(current_equity)
```

**耗時**: ~0.001ms（簡單的數值運算和列表追加）

**總耗時**: 875,000 × 0.001ms = **875ms ≈ 0.9 秒**

---

## 階段 3: 統計結果計算（每個股票）

**執行位置**: `_backtest_single_stock`（回測循環結束後）

**執行次數**: **N = 3500 次**

### 步驟 3.1: 計算總收益

**計算流程**:
```python
total_return_decimal = (final_equity - initial_capital) / initial_capital if initial_capital > 0 else 0.0
```

**耗時**: ~0.001ms

### 步驟 3.2: 計算年化報酬率

**計算流程**:
```python
if annual_equity:
    annualized_return_decimal = self._calculate_annualized_return(initial_capital, annual_equity, start_date, end_date)
else:
    day_span = (end_date - start_date).days
    annualized_return_decimal = (1 + total_return_decimal) ** (365.0 / day_span) - 1
```

**內部計算**（如果有年度數據）:
- 排序年度: O(k log k)，k = 年份數（例如：2 年）
- 計算複合年化報酬率: O(1)

**耗時**: ~0.01ms

### 步驟 3.3: 計算最大收益和最大虧損

**計算流程**:
```python
for record in trade_records:
    if record.profit_loss is not None:
        if record.profit_loss > 0:
            profits.append(record.profit_loss)
        else:
            losses.append(record.profit_loss)

max_profit = max(profits) if profits else 0.0
max_loss = min(losses) if losses else 0.0
```

**假設每個股票有 20 筆交易記錄**:
- 遍歷交易記錄: O(T)，T = 20
- 找最大值/最小值: O(T)

**耗時**: ~0.05ms

### 步驟 3.4: 計算勝率

**計算流程**:
```python
sell_records = [r for r in trade_records if r.action == "SELL"]
if not sell_records:
    return 0.0

winning_trades = [r for r in sell_records if r.profit_loss and r.profit_loss > 0]
win_rate = len(winning_trades) / len(sell_records)
```

**假設每個股票有 10 筆賣出記錄**:
- 篩選賣出記錄: O(T)，T = 20
- 篩選盈利交易: O(S)，S = 10
- 計算勝率: O(1)

**耗時**: ~0.03ms

### 步驟 3.5: 轉換交易記錄格式（轉換百分比）

**計算流程**:
```python
for record in trade_records:
    if record.profit_loss is not None:
        profit_loss_pct = round(record.profit_loss * 100, 2)
```

**假設每個股票有 20 筆交易記錄**:
- 遍歷和轉換: O(T)，T = 20

**耗時**: ~0.02ms

**單個股票統計計算總耗時**: 0.001 + 0.01 + 0.05 + 0.03 + 0.02 = **~0.111ms**

**所有股票統計計算總耗時**: 3500 × 0.111ms = **388.5ms ≈ 0.4 秒**

---

## 總計算時間統計

| 階段 | 操作 | 執行次數 | 單次耗時 | 總耗時 |
|------|------|----------|----------|--------|
| **階段 1: 指標計算** |
| 1.1 | 創建指標計算器（排序日期） | 3500 | 0.1ms | 350ms |
| 1.2 | 預計算指標值（每個日期） | 875,000 | 0.16ms | **140,000ms (140秒)** |
| **階段 2: 策略評估** |
| 2.1 | 獲取當日指標值（從緩存） | 875,000 | 0.001ms | 875ms |
| 2.2 | 評估條件（左右表達式） | 7,000,000 | 0.10ms | **700,000ms (700秒)** |
| 2.3 | 條件比較運算 | 3,500,000 | 0.001ms | 3,500ms |
| 2.4 | 條件組邏輯計算 | 1,750,000 | 0.10ms | **175,000ms (175秒)** |
| 2.5 | 決定交易動作 | 875,000 | 0.001ms | 875ms |
| 2.6 | 執行交易邏輯 | 87,500 | 0.02ms | 1,750ms |
| 2.7 | 計算當日市值 | 875,000 | 0.001ms | 875ms |
| **階段 3: 統計計算** |
| 3.1-3.5 | 統計結果計算 | 3500 | 0.111ms | 388ms |

### 總計算時間

- **指標計算**: 140 秒 ≈ **2.3 分鐘**
- **策略評估**: 700 + 175 = 875 秒 ≈ **14.6 分鐘**
- **其他計算**: 約 1 秒

**總計**: ~**17 分鐘**

---

## 優化建議

### 1. 指標計算優化

**當前問題**: 每個日期都重新篩選可用日期列表
```python
available_dates = [d for d in self.sorted_dates if d <= target_date]
```

**優化方案**: 使用二分查找
```python
# 使用 bisect 模塊進行二分查找
import bisect
idx = bisect.bisect_right(self.sorted_dates, target_date)
available_dates = self.sorted_dates[:idx]
```

**預期提升**: 從 O(n) 降低到 O(log n)，約 **減少 50%** 的時間（從 140 秒降到 70 秒）

### 2. 表達式求值優化

**當前問題**: 每次評估都重新解析 AST
```python
tree = ast.parse(expr, mode="eval")  # 每次執行都解析
```

**優化方案**: 預編譯表達式（在條件創建時預先解析 AST 並緩存）
```python
# 在 Condition 實體中緩存編譯後的 AST
condition._cached_ast = ast.parse(condition.left_expression, mode="eval")
```

**預期提升**: 減少 AST 解析時間（每次 0.05ms），約 **減少 25%** 的策略評估時間（從 875 秒降到 656 秒）

### 3. 條件組邏輯計算優化

**當前問題**: 每次計算都重新 Tokenize 和轉換為後綴表達式
```python
tokens = [t for t in re.split(r"(\d+|[&|()!])", logic.replace(" ", "")) if t]
# Shunting-yard 轉換
```

**優化方案**: 預編譯邏輯表達式（在條件組創建時預先轉換為後綴表達式）
```python
# 在 ConditionGroup 實體中緩存後綴表達式
condition_group._cached_postfix = convert_to_postfix(condition_group.conditions_logic)
```

**預期提升**: 減少 Tokenize 和轉換時間（每次 0.07ms），約 **減少 35%** 的條件組邏輯計算時間（從 175 秒降到 114 秒）

### 4. 總優化效果預估

| 優化項目 | 優化前 | 優化後 | 節省時間 |
|---------|--------|--------|----------|
| 指標計算 | 140秒 | 70秒 | 70秒 |
| 策略評估（表達式） | 700秒 | 525秒 | 175秒 |
| 條件組邏輯 | 175秒 | 114秒 | 61秒 |
| **總計** | **1015秒** | **709秒** | **306秒** |

**優化後總計算時間**: ~**12 分鐘**（相比優化前的 17 分鐘，提升 **約 30%**）

---

## 總結

**當前計算時間分布**:
- **指標計算**: 2.3 分鐘（14%）
- **策略評估**: 14.6 分鐘（86%）
  - 表達式求值: 11.7 分鐘（69%）
  - 條件組邏輯: 2.9 分鐘（17%）
- **其他計算**: <1 秒（<1%）

**主要瓶頸**:
1. **條件表達式求值**（佔 69%）：每次評估都需要解析 AST 和遞歸求值
2. **指標計算**（佔 14%）：每個日期都需要篩選歷史數據

**優化潛力**:
通過預編譯表達式和邏輯表達式，以及優化指標計算的數據篩選方式，可以將總計算時間從 17 分鐘降低到約 12 分鐘，提升約 30%。

