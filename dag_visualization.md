# DAG Architecture Visualization

## Daily Execution Flow

The Future Wallet Phase 2 engine executes financial operations in a strict Directed Acyclic Graph (DAG) order to ensure deterministic results and proper dependency resolution.

### Execution Order

```mermaid
graph TD
    Start[Day Start: t] --> YieldGen[1. Yield Generation]
    YieldGen --> |Asset Returns| IncomeReal[2. Income Realization]
    IncomeReal --> |Salary, Bonuses| TaxCalc[3. Tax Liability Calculation]
    TaxCalc --> |Realized Gains Tax| LiabPay[4. Liability Payments]
    LiabPay --> |Debt Service| DeficitCheck{Balance < 0?}
    DeficitCheck --> |Yes| AutoLiq[5. Automated Liquidation]
    DeficitCheck --> |No| FinalBal[6. Final Balance Update]
    AutoLiq --> FinalBal
    FinalBal --> MetricsUpdate[Update Recovery & Shock Metrics]
    MetricsUpdate --> VibeUpdate[Update Vibe & Pet State]
    VibeUpdate --> End[Day End: t+1]
    
    style YieldGen fill:#e1f5e1
    style IncomeReal fill:#e1f5e1
    style TaxCalc fill:#ffe1e1
    style LiabPay fill:#ffe1e1
    style AutoLiq fill:#fff3e1
    style FinalBal fill:#e1e5ff
    style MetricsUpdate fill:#f0e1ff
    style VibeUpdate fill:#f0e1ff
```

## Stage Details

### Stage 1: Yield Generation 🌱

**Purpose**: Process returns from yield-generating assets (dividends, interest, etc.)

**Operations**:
- Identify all `YIELD_DISTRIBUTION` events for the day
- Add yield amounts to balance
- Track total yield generated

**Dependencies**: None (first stage)

**Example**:
```python
# Index fund generates 0.02% daily yield
yield_event = FinancialEvent(
    day=50,
    event_type=EventType.YIELD_DISTRIBUTION,
    amount=Decimal("4.00"),  # 0.02% of $20,000
    description="Index Fund Daily Yield"
)
```

---

### Stage 2: Income Realization 💰

**Purpose**: Process all income sources (salary, bonuses, freelance payments)

**Operations**:
- Identify all `INCOME` events for the day
- Add income amounts to balance
- Track total income realized

**Dependencies**: Yield Generation (Stage 1 must complete first)

**Example**:
```python
# Monthly salary payment
income_event = FinancialEvent(
    day=30,
    event_type=EventType.INCOME,
    amount=Decimal("5000.00"),
    description="Monthly Salary"
)
```

---

### Stage 3: Tax Liability Calculation 📊

**Purpose**: Calculate and deduct taxes on income and realized gains

**Operations**:
- Calculate tax on income from Stage 2
- Calculate tax on realized gains from asset sales (if any)
- Apply progressive tax brackets
- **Do NOT tax unrealized gains** (market value changes)
- Deduct total tax from balance

**Dependencies**: 
- Income Realization (Stage 2) - needs income amount
- Yield Generation (Stage 1) - may be taxable depending on account type

**Tax Treatment**:
- **Realized Gains**: Taxable (from asset sales)
- **Unrealized Gains**: NOT taxable (tracked but not taxed)

**Example**:
```python
# Progressive tax on $5000 income
# Bracket 1: $0-$10k at 10% = $500
tax_liability = Decimal("500.00")
state.update_balance("USD", -tax_liability, "add")
```

---

### Stage 4: Liability Payments 💳

**Purpose**: Process debt payments, interest accrual, and loan obligations

**Operations**:
- Identify all `LIABILITY_PAYMENT` events for the day
- Deduct payment amounts from balance
- Track payment success/failure for credit score
- Update liability principal balances

**Dependencies**: Tax Calculation (Stage 3) - taxes reduce available funds for payments

**Credit Score Impact**:
- Successful payment: +5 points
- Missed payment: -20 points

**Example**:
```python
# Student loan payment
liability_event = FinancialEvent(
    day=30,
    event_type=EventType.LIABILITY_PAYMENT,
    amount=Decimal("300.00"),
    description="Student Loan Payment"
)
```

---

### Stage 5: Automated Liquidation ⚠️

**Purpose**: Automatically sell assets to cover deficit if balance is negative

**Trigger**: Balance < $0 after Stage 4

**Liquidation Priority**:
1. **Liquid Assets** (cash equivalents, savings)
2. **Yield-Generating Assets** (stocks, bonds, index funds)
3. **Illiquid Assets** (real estate, collectibles)

**Operations**:
- Calculate deficit amount
- Liquidate assets in priority order
- Add liquidation proceeds to balance
- Remove or reduce asset values
- Log liquidation events

**Example**:
```python
# Balance is -$500 after liability payment
# Liquidate $500 from Emergency Fund (liquid asset)
deficit = Decimal("500.00")
asset = state.remove_asset("Emergency Fund")
state.update_balance("USD", deficit, "add")
```

---

### Stage 6: Final Balance Update ✅

**Purpose**: Consolidate all changes and update metrics

**Operations**:
- Calculate net balance change for the day
- Update Recovery Slope metrics
- Update Shock Clustering metrics
- Update Vibe Score and Pet State
- Log final state

**Net Change Formula**:
```
Net Change = Yield + Income - Tax - Liabilities + Liquidation
```

**Metrics Updated**:
- **Recovery Slope**: Linear regression on last 30 days of net changes
- **Shock Clustering**: Track days with >5% net worth drops
- **Vibe Score**: 30% shock + 40% liquidity + 30% recovery
- **Pet State**: Mapped from vibe score (0-100)

---

## Data Flow Dependencies

```mermaid
graph LR
    A[Assets] --> Y[Yield Gen]
    Y --> B[Balance]
    I[Income Events] --> IR[Income Real]
    IR --> B
    B --> T[Tax Calc]
    T --> B2[Balance - Tax]
    L[Liability Events] --> LP[Liab Pay]
    LP --> B3[Balance - Payments]
    B3 --> D{Deficit?}
    D --> |Yes| AL[Auto Liq]
    A --> AL
    AL --> B4[Balance + Proceeds]
    D --> |No| B4
    B4 --> M[Metrics]
    M --> V[Vibe Score]
```

## Determinism Guarantees

1. **Strict Ordering**: Stages always execute in the same order (1→2→3→4→5→6)
2. **Event Sorting**: Events within each stage are sorted by type for consistency
3. **Decimal Precision**: All calculations use `decimal.Decimal` (no float drift)
4. **Seeded RNG**: Any randomness uses deterministic seed
5. **Snapshot Compatible**: DAG state can be saved/restored without divergence

## Error Handling

### Rollback on Failure

If any stage fails, the entire daily cycle is rolled back:

```python
try:
    result = dag_executor.execute_daily_cycle(day, events)
except Exception as e:
    logger.error(f"DAG execution failed at {dag_executor.current_stage}: {e}")
    state.restore_snapshot(pre_day_snapshot)
    raise
```

### Partial Liquidation

If automated liquidation cannot fully cover deficit:

```python
if remaining_deficit > 0:
    logger.error(f"Insufficient assets to cover deficit: {remaining_deficit}")
    # State remains in deficit - user intervention may be needed
```

## Integration with Phase 1

The DAG executor integrates seamlessly with Phase 1 components:

- **SimulationState**: Maintains all balances, assets, and metrics
- **SimulationEngine**: Generates events and calls DAG executor
- **RecoveryMetrics**: Updated in Stage 6
- **ShockClustering**: Updated in Stage 6

## Usage Example

```python
from dag_executor import DAGExecutor
from simulation_state import SimulationState
from simulation_engine import SimulationEngine, SimulationInputs

# Initialize
state = SimulationState(seed=42, initial_balances={"USD": Decimal("10000")})
dag_executor = DAGExecutor(state)

# Run daily cycle
events = engine.get_events_for_day(50)
result = dag_executor.execute_daily_cycle(day=50, events=events)

# Review results
print(f"Yield: ${result.yield_generated}")
print(f"Income: ${result.income_realized}")
print(f"Tax: ${result.tax_liability}")
print(f"Liabilities: ${result.liability_payments}")
print(f"Liquidation: ${result.liquidation_amount}")
print(f"Net Change: ${result.final_balance_change}")
```

## Performance Characteristics

- **Time Complexity**: O(n) where n = number of events per day
- **Space Complexity**: O(h) where h = number of days in history
- **Determinism**: 100% - same seed always produces same results
- **Precision**: Bit-exact using Decimal arithmetic
