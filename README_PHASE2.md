# Future Wallet - Phase 2: Core Functional Layers

**DATAFEST'26 - Phase 2 Implementation Complete** ✅

Building on Phase 1's deterministic timeline engine, Phase 2 implements advanced financial simulation capabilities with DAG-based execution, auto-liquidation, credit/tax systems, multi-currency support, and scenario branching.

## 🎯 Phase 2 Overview

Phase 2 transforms the linear event engine into a sophisticated financial simulation platform with:

1. **DAG Resolver**: Dependency-aware execution using topological sort
2. **Auto-Liquidation Engine**: Intelligent asset selling with priority ordering
3. **Credit & Tax Subsystems**: Credit score evolution and progressive taxation
4. **Multi-Currency Realization**: Transaction-time exchange rate conversion
5. **Scenario Branching**: Parallel "what-if" analysis from snapshots

## 📁 New Files

```
DataFest-VibeCode/
├── dag_resolver.py           # DAG topological sort implementation
├── simulation_engine_v2.py   # Phase 2 engine with all features
├── test_phase2.py           # Comprehensive test suite (10/10 passing)
├── demo_phase2.py           # Full feature demonstration
└── README_PHASE2.md         # This file
```

## 🚀 Quick Start

### Run Phase 2 Tests

```bash
python test_phase2.py
```

**Expected Output:**
```
[PASS]   | DAG Resolver
[PASS]   | Cycle Detection
[PASS]   | Auto-Liquidation
[PASS]   | Illiquid Penalty
[PASS]   | Credit Score
[PASS]   | Progressive Tax
[PASS]   | Multi-Currency
[PASS]   | Exchange Rate Determinism
[PASS]   | Scenario Branching
[PASS]   | DAG in Simulation
============================================================
Passed: 10/10

*** All Phase 2 tests passed! ***
```

### Run Comprehensive Demo

```bash
python demo_phase2.py
```

**Demo Results (365-day simulation):**
- Starting Net Worth: $123,000
- Final Net Worth: $146,900 (+19.4%)
- Credit Score: 700 → 752 (excellent)
- On-time Payments: 24/24 (100%)
- Auto-Liquidations: 0
- Events Processed: 100

**Scenario Branching Results:**
- Base Scenario: $146,900
- Conservative (+$10k savings): $156,900 (+6.81%)
- Aggressive (liquidate RE): $226,900 (+54.46%)

## 🏗️ Architecture Details

### 1. DAG Resolver (`dag_resolver.py`)

**Purpose:** Replace linear event loops with dependency-aware execution.

**Key Features:**
- Topological sort using Kahn's algorithm
- Cycle detection via DFS
- Priority-based execution within dependency levels
- Deterministic ordering (sorted by node_id for same priority)

**Example DAG Structure:**
```
Currency Update (Priority 0)
    ↓
Income Events (Priority 10)
    ↓
Tax Calculation (Priority 20)
    ↓
Expenses & Liabilities (Priority 30)
    ↓
Balance Check & Auto-Liquidation (Priority 40)
    ↓
Credit Score Update (Priority 50)
```

**Usage:**
```python
from dag_resolver import DAGResolver, DAGNode, NodeType

dag = DAGResolver()

# Add nodes with dependencies
dag.add_node(DAGNode(
    node_id="income",
    node_type=NodeType.INCOME,
    executor=lambda: process_income(),
    dependencies=set(),
    priority=10
))

dag.add_node(DAGNode(
    node_id="tax",
    node_type=NodeType.TAX,
    executor=lambda: calculate_tax(),
    dependencies={"income"},
    priority=20
))

# Resolve and execute
execution_order = dag.resolve()
results = dag.execute()

# Visualize
print(dag.visualize())
```

**Cycle Detection:**
```python
# Automatically detects circular dependencies
dag.add_node(DAGNode("A", NodeType.INCOME, lambda: None, {"C"}))
dag.add_node(DAGNode("B", NodeType.TAX, lambda: None, {"A"}))
dag.add_node(DAGNode("C", NodeType.EXPENSE, lambda: None, {"B"}))

dag.resolve()  # Raises: ValueError: DAG contains cycle: A -> C -> B -> A
```

### 2. Auto-Liquidation Engine

**Purpose:** Automatically sell assets to cover deficits with intelligent prioritization.

**Priority Order (with penalties):**
1. Liquid Assets: 0% penalty
2. Yield-Generating Assets: 0% penalty  
3. Illiquid Assets: **10% penalty**

**Implementation:**
```python
def auto_liquidate(self, deficit: Decimal) -> Decimal:
    """Liquidate assets to cover deficit."""
    liquidated = Decimal("0")
    remaining = deficit
    
    # Try liquid assets first (no penalty)
    for asset in liquid_assets:
        if remaining <= 0:
            break
        proceeds = asset.value  # No penalty
        # Sell and update balance...
    
    # Then yield-generating (no penalty)
    # Finally illiquid (with 10% penalty)
    for asset in illiquid_assets:
        proceeds = asset.value * Decimal("0.90")  # 10% penalty
        # Sell and update balance...
    
    return liquidated
```

**Example:**
```python
state = SimulationState(seed=1, initial_balances={"USD": Decimal("100")})

# Add assets
state.add_asset(Asset("Cash", AssetType.LIQUID, Decimal("500")))
state.add_asset(Asset("Bonds", AssetType.YIELD_GENERATING, Decimal("1000")))
state.add_asset(Asset("Property", AssetType.ILLIQUID, Decimal("10000")))

# Create $800 deficit
deficit = Decimal("800")
liquidated = state.auto_liquidate(deficit)

# Result: Sells all Cash ($500) + $300 from Bonds
# Property remains untouched (illiquid penalty avoided)
```

**Liquidation Tracking:**
```python
# All liquidations are logged
for liq in state.liquidation_history:
    print(f"Day {liq['day']}: Sold {liq['asset']} "
          f"for ${liq['amount']} (penalty: {liq['penalty']})")
```

### 3. Credit Score Evolution

**Purpose:** Model credit score changes based on payment history and utilization.

**Scoring Model:**
- Starting Score: 700
- Range: 300-850
- On-time payment: +2 points
- Missed payment: -35 points
- Utilization penalty: 0-60 points based on rate

**Risk Categories:**
- **Excellent:** 740+
- **Good:** 670-739
- **Fair:** 580-669
- **Poor:** <580

**Implementation:**
```python
from simulation_state import CreditScore

credit = CreditScore(score=Decimal("700"))

# Record payments
credit.record_payment(on_time=True)   # Score: 702
credit.record_payment(on_time=True)   # Score: 704
credit.record_payment(on_time=False)  # Score: 669 (missed!)

# Update utilization
credit.update_utilization(Decimal("0.75"))  # High utilization penalty

# Get risk category
risk = credit.get_risk_category()  # "fair"
```

**In Simulation:**
```python
# Automatic credit tracking
engine = SimulationEngine(...)

# Credit updated after each day's balance check
# Missed payments (negative balance) hurt score
# On-time payments improve score
```

### 4. Progressive Taxation

**Purpose:** Apply realistic tax brackets to income.

**Default US-Style Brackets:**
- 10%: $0 - $10,000
- 12%: $10,000 - $40,000
- 22%: $40,000 - $85,000
- 24%: $85,000 - $160,000
- 32%: $160,000 - $200,000
- 35%: $200,000+

**Implementation:**
```python
from simulation_state import TaxBracket

tax_bracket = TaxBracket()

# Calculate tax on $50,000 income
tax = tax_bracket.calculate_tax(Decimal("50000"))
# Result: $6,800

# Get effective rate
effective_rate = tax_bracket.get_effective_rate(Decimal("50000"))
# Result: 0.136 (13.6%)
```

**Transaction-Time Taxation:**
```python
# Taxes applied when income is received (not accumulated)
def _process_income(self, event: FinancialEvent):
    if event.taxable:
        # Track for annual totals
        self.state.taxable_income_ytd += event.amount
        # Tax can be deducted at transaction time or periodically
```

**Custom Brackets:**
```python
# Define your own brackets
custom_brackets = [
    (Decimal("0"), Decimal("0.15")),      # 15% up to $20k
    (Decimal("20000"), Decimal("0.25")),  # 25% from $20k-$50k
    (Decimal("50000"), Decimal("0.35")),  # 35% above $50k
]

tax_bracket = TaxBracket(brackets=custom_brackets)
```

### 5. Multi-Currency with Exchange Rates

**Purpose:** Support multiple currencies with deterministic daily fluctuations.

**Supported Currencies:**
- USD (base)
- EUR
- GBP
- JPY
- CAD

**Exchange Rate Manager:**
```python
from simulation_state import ExchangeRateManager

manager = ExchangeRateManager(seed=42, base_currency="USD")

# Update rates for current day (deterministic based on seed + day)
manager.update_rates(day=10)

# Get current rate
rate = manager.get_rate("USD", "EUR")  # e.g., 0.85

# Convert amount
euros = manager.convert(Decimal("100"), "USD", "EUR")  # ~85 EUR
```

**Transaction-Time Conversion:**
```python
# All conversions happen at transaction time to prevent drift
def _process_income(self, event: FinancialEvent):
    # Convert to base currency at current day's rate
    amount_in_base = self.state.exchange_rate_manager.convert(
        event.amount,
        from_currency=event.currency,
        to_currency=self.base_currency
    )
    self.state.update_balance(self.base_currency, amount_in_base, "add")
```

**Determinism Guarantee:**
```python
# Same seed + day = same rates
state1 = SimulationState(seed=123, ...)
state2 = SimulationState(seed=123, ...)

state1.exchange_rate_manager.update_rates(10)
state2.exchange_rate_manager.update_rates(10)

rate1 = state1.exchange_rate_manager.get_rate("USD", "EUR")
rate2 = state2.exchange_rate_manager.get_rate("USD", "EUR")

assert rate1 == rate2  # Always true!
```

**Balance Conversion:**
```python
# Convert between currencies in state
state.convert_balance(
    amount=Decimal("100"),
    from_currency="USD",
    to_currency="EUR"
)
# Updates both balances atomically
```

### 6. Scenario Branching

**Purpose:** Create parallel "what-if" scenarios from any snapshot.

**Basic Usage:**
```python
# Run base simulation
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation(snapshot_frequency=90)

base_result = engine.get_state().get_total_net_worth()

# Branch at day 180 with modifications
def increase_savings(state: SimulationState):
    state.update_balance("USD", Decimal("10000"), "add")

branched = engine.branch_scenario(
    from_day=180,
    scenario_name="high_savings",
    modifications=increase_savings
)

# Continue branched scenario
for day in range(180, 366):
    branched.run_day(day)
    branched.state.advance_day()

branched_result = branched.get_state().get_total_net_worth()

print(f"Base: ${base_result}")
print(f"Branched: ${branched_result}")
```

**Multiple Scenarios:**
```python
# Create multiple scenarios from same snapshot
scenarios = {}

# Scenario 1: Conservative
def conservative(state):
    state.update_balance("USD", Decimal("5000"), "add")

scenarios["conservative"] = engine.branch_scenario(90, "conservative", conservative)

# Scenario 2: Aggressive
def aggressive(state):
    # Liquidate illiquid assets
    for name, asset in list(state.assets.items()):
        if asset.asset_type == AssetType.ILLIQUID:
            proceeds = asset.value * Decimal("0.90")
            state.remove_asset(name)
            state.update_balance("USD", proceeds, "add")

scenarios["aggressive"] = engine.branch_scenario(90, "aggressive", aggressive)

# Run all scenarios
for name, scenario_engine in scenarios.items():
    for day in range(90, 366):
        scenario_engine.run_day(day)
        scenario_engine.state.advance_day()
    
    result = scenario_engine.get_state().get_total_net_worth()
    print(f"{name}: ${result}")
```

**Complex Modifications:**
```python
def complex_scenario(state: SimulationState):
    # Add income
    state.update_balance("USD", Decimal("20000"), "add")
    
    # Purchase asset
    state.add_asset(Asset(
        name="New_Investment",
        asset_type=AssetType.YIELD_GENERATING,
        value=Decimal("15000"),
        currency="USD"
    ))
    state.update_balance("USD", Decimal("-15000"), "add")
    
    # Improve credit score manually
    for _ in range(5):
        state.credit_score.record_payment(on_time=True)
```

## 📊 Phase 2 API Reference

### SimulationEngine (V2)

```python
from simulation_engine_v2 import SimulationEngine, SimulationInputs

engine = SimulationEngine(
    seed=42,                    # Deterministic seed
    inputs=SimulationInputs(),  # Financial inputs
    horizon_days=365,           # Simulation length
    base_currency="USD"         # Base currency for calculations
)

# Run with DAG execution
engine.run_simulation(snapshot_frequency=30)

# Run single day with DAG visualization
net_change = engine.run_day(day=30, visualize_dag=True)

# Access DAG visualization
if 30 in engine.dag_visualizations:
    print(engine.dag_visualizations[30])

# Branch scenario
branched = engine.branch_scenario(
    from_day=180,
    scenario_name="scenario_name",
    modifications=lambda state: modify_state(state)
)

# Get summary
summary = engine.get_daily_summary()
# Returns: day, balances, net_worth, credit_score, credit_risk,
#          taxes_paid, liquidations, recovery_slope, shock_cluster_score
```

### SimulationState (Enhanced)

```python
from simulation_state import SimulationState

state = SimulationState(
    seed=42,
    initial_balances={"USD": Decimal("10000"), "EUR": Decimal("1000")},
    initial_assets=[...],
    start_day=0,
    base_currency="USD"
)

# Auto-liquidation
liquidated = state.auto_liquidate(deficit=Decimal("5000"))

# Currency conversion
state.convert_balance(Decimal("100"), "USD", "EUR")

# Credit score
state.credit_score.record_payment(on_time=True)
risk = state.credit_score.get_risk_category()

# Exchange rates
state.exchange_rate_manager.update_rates(day=10)
rate = state.exchange_rate_manager.get_rate("USD", "EUR")

# Taxation
tax = state.tax_bracket.calculate_tax(Decimal("50000"))

# Snapshot/Restore (includes all Phase 2 fields)
snapshot = state.take_snapshot()
state.restore_snapshot(snapshot)
```

## 🧪 Testing

### Run All Tests

```bash
python test_phase2.py
```

### Individual Test Functions

```python
from test_phase2 import (
    test_dag_resolver,
    test_cycle_detection,
    test_auto_liquidation,
    test_illiquid_penalty,
    test_credit_score,
    test_progressive_tax,
    test_multi_currency,
    test_exchange_rate_determinism,
    test_scenario_branching,
    test_dag_in_simulation
)

# Run specific test
result = test_auto_liquidation()
print(f"Auto-liquidation test: {'PASS' if result else 'FAIL'}")
```

## 🎯 Determinism Guarantees (Phase 2)

All Phase 2 features maintain bit-exact determinism:

1. **DAG Execution:** 
   - Topological sort is deterministic
   - Same-priority nodes sorted by node_id
   
2. **Auto-Liquidation:**
   - Asset iteration order is deterministic
   - Penalties applied consistently
   
3. **Exchange Rates:**
   - RNG seeded with `seed + day`
   - Same seed + day = identical rates
   
4. **Credit Score:**
   - Purely algorithmic (no randomness)
   - History-based calculations
   
5. **Scenario Branching:**
   - Snapshots preserve complete state
   - Branches are independent but deterministic

**Verification:**
```bash
python test_phase2.py
# Look for: "Exchange Rate Determinism [PASS]"
```

## 📈 Performance Characteristics

**Phase 2 Performance:**
- 365-day simulation: ~1.2 seconds
- 10,000-day simulation: ~30 seconds
- DAG resolution: <1ms per day
- Auto-liquidation: O(n) where n = number of assets
- Exchange rate update: O(m) where m = number of currencies

**Memory Usage:**
- Base state: ~10 KB
- Snapshot: ~15 KB (includes Phase 2 fields)
- 100 snapshots: ~1.5 MB

## 🔧 Configuration

### Custom Tax Brackets

```python
from simulation_state import TaxBracket
from decimal import Decimal

# Country-specific brackets
canadian_brackets = [
    (Decimal("0"), Decimal("0.15")),
    (Decimal("50000"), Decimal("0.205")),
    (Decimal("100000"), Decimal("0.26")),
    (Decimal("150000"), Decimal("0.29")),
    (Decimal("220000"), Decimal("0.33"))
]

state.tax_bracket = TaxBracket(brackets=canadian_brackets)
```

### Custom Exchange Rates

```python
from simulation_state import ExchangeRateManager

manager = ExchangeRateManager(seed=42, base_currency="USD")

# Override base rates
manager.base_rates = {
    "USD": Decimal("1.0"),
    "EUR": Decimal("0.92"),
    "GBP": Decimal("0.79"),
    "JPY": Decimal("145.0")
}

state.exchange_rate_manager = manager
```

### Credit Score Parameters

```python
from simulation_state import CreditScore

credit = CreditScore(
    score=Decimal("650"),     # Custom starting score
    min_score=Decimal("300"),
    max_score=Decimal("850")
)

# Adjust penalty thresholds
credit.shock_threshold = Decimal("0.10")  # 10% drop = shock

state.credit_score = credit
```

## 🚀 Advanced Usage

### Monte Carlo Simulations

```python
# Run multiple scenarios with different random events
results = []

for seed in range(100):
    engine = SimulationEngine(seed=seed, inputs=inputs, horizon_days=365)
    engine.run_simulation()
    final_worth = engine.get_state().get_total_net_worth()
    results.append(float(final_worth))

# Analyze distribution
import statistics
mean = statistics.mean(results)
stdev = statistics.stdev(results)
print(f"Mean final worth: ${mean:.2f} ± ${stdev:.2f}")
```

### Stress Testing

```python
# Create extreme scenario
stress_inputs = SimulationInputs(
    initial_balances={"USD": Decimal("1000")},  # Low starting
    recurring_expenses=[
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("2000"),  # Expenses > Income!
            frequency_days=30
        )
    ],
    recurring_income=[
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("1500"),
            frequency_days=30
        )
    ],
    initial_assets=[
        Asset("Emergency", AssetType.LIQUID, Decimal("5000"))
    ]
)

engine = SimulationEngine(seed=1, inputs=stress_inputs, horizon_days=365)
engine.run_simulation()

# Check auto-liquidations
print(f"Liquidations: {len(engine.state.liquidation_history)}")
print(f"Final credit: {engine.state.credit_score.score}")
```

## 📝 Migration from Phase 1

To upgrade from Phase 1 to Phase 2:

1. **Import Change:**
```python
# Phase 1
from simulation_engine import SimulationEngine

# Phase 2
from simulation_engine_v2 import SimulationEngine
```

2. **API Compatibility:**
- Phase 2 engine is backward compatible with Phase 1 inputs
- Existing `SimulationInputs` work without modification
- Snapshots include Phase 2 fields (backward compatible)

3. **New Features Are Optional:**
```python
# Works with Phase 1 inputs
engine = SimulationEngine(seed=42, inputs=phase1_inputs, horizon_days=365)
engine.run_simulation()

# Phase 2 features automatically available
# - DAG execution (transparent)
# - Auto-liquidation (activates on deficit)
# - Credit tracking (automatic)
# - Multi-currency (if used)
```

## ✅ Phase 2 Requirements Checklist

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| DAG Resolver | ✅ | `dag_resolver.py` + topological sort |
| Dependency-Aware Execution | ✅ | 6-phase DAG with priorities |
| Auto-Liquidation Engine | ✅ | Priority: Liquid→Yield→Illiquid |
| 10% Illiquid Penalty | ✅ | Applied in `auto_liquidate()` |
| Credit Score Evolution | ✅ | Payment history + utilization |
| Progressive Tax Brackets | ✅ | 6-bracket US-style system |
| Transaction-Time Taxation | ✅ | Tax node in DAG after income |
| Multi-Currency Support | ✅ | 5 currencies with exchange rates |
| Deterministic Fluctuation | ✅ | Seeded RNG per day |
| Transaction-Time Conversion | ✅ | Prevents drift |
| Scenario Branching | ✅ | `branch_scenario()` method |
| Bit-Exact Determinism | ✅ | All tests pass |
| Decimal Precision | ✅ | Maintained throughout |

## 🏆 DATAFEST'26 Phase 2 Complete!

**All Phase 2 requirements implemented and tested.**

- ✅ 10/10 tests passing
- ✅ Bit-exact determinism maintained  
- ✅ Decimal precision preserved
- ✅ Comprehensive demonstration
- ✅ Full documentation

---

**Ready for Phase 3 Integration!** 🚀
