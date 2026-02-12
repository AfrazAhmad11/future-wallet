# Future Wallet 💰

[![Tests](https://img.shields.io/badge/tests-25%2F25%20passing-brightgreen)](https://github.com/YOUR_USERNAME/future-wallet)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![DATAFEST'26](https://img.shields.io/badge/DATAFEST-2026-green.svg)](https://github.com/YOUR_USERNAME/future-wallet)

**A deterministic financial simulation engine for DATAFEST'26**

Simulate personal finances with bit-exact determinism, advanced features including DAG execution, auto-liquidation, credit scoring, progressive taxation, multi-currency support, and world economic events.

---

## ⚡ Quick Start

### Installation

```bash
# Option 1: From source (recommended for development)
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet
pip install -e .

# Option 2: From GitHub
pip install git+https://github.com/YOUR_USERNAME/future-wallet.git

# Option 3: No installation (uses standard library only)
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet
python main.py run
```

**Requirements:** Python 3.10+ | **Dependencies:** None! (Standard library only)

### Run Your First Simulation

```bash
# Using installed package
future-wallet

# Or directly
python main.py run

# Run comprehensive demo with Phase 2 features
python demo_phase2.py
```

### Verify Installation

```bash
# Run all tests (should see 25/25 passing)
python test_engine.py && python test_phase2.py && python test_phase3.py

# Or using installed package
future-wallet-test
```

---

## ✨ Features

### 🎯 Phase 1: Timeline & State Engine
- **Deterministic Daily Ticker** - Bit-exact reproducibility
- **Decimal Precision** - No float drift using `decimal.Decimal`
- **Snapshot/Restore** - Time-travel to any simulation state
- **Metrics Tracking** - Recovery Slope & Shock Clustering
- ✅ **6/6 Tests Passing**

### 🔄 Phase 2: Core Functional Layers
- **DAG Resolver** - Topological sort for dependency-aware execution
- **Auto-Liquidation** - Intelligent asset selling (Liquid→Yield→Illiquid)
- **Credit Score Evolution** - Realistic credit tracking (300-850)
- **Progressive Taxation** - Transaction-time tax calculation
- **Multi-Currency** - 5 currencies with deterministic exchange rates
- **Scenario Branching** - Parallel what-if analysis
- ✅ **10/10 Tests Passing**

### 🌍 Phase 3: Environmental Engine
- **World Events** - 9 economic scenarios (Inflation, Recession, Boom, Crisis, etc.)
- **Global Multipliers** - Dynamic impact on income, expenses, yields, taxes
- **Deterministic Generation** - Seeded random events
- **Multi-Event Support** - Handle simultaneous world events
- ✅ **9/9 Tests Passing**

**Total: 25/25 Tests Passing** | **5,000+ Lines of Code** | **Zero Runtime Dependencies**

---

## 🎨 Scenario Gallery

### Scenario 1: Basic Financial Planning

```python
from decimal import Decimal
from simulation_engine_v2 import SimulationEngine, SimulationInputs, RecurringEvent, EventType

inputs = SimulationInputs(
    initial_balances={"USD": Decimal("10000.00")},
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("5000.00"), 30, description="Salary")
    ],
    recurring_expenses=[
        RecurringEvent(EventType.EXPENSE, Decimal("1500.00"), 30, description="Rent"),
        RecurringEvent(EventType.EXPENSE, Decimal("500.00"), 30, description="Groceries")
    ]
)

engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation()

print(f"Final Net Worth: ${engine.get_state().get_total_net_worth()}")
```

### Scenario 2: Inflation Event (Phase 3)

```python
from environmental_engine import WorldEvent, WorldEventType

# Enable environmental events
engine = SimulationEngine(
    seed=42,
    inputs=inputs,
    horizon_days=365,
    enable_environmental_events=True  # Phase 3!
)

# Add inflation event starting at day 90 for 120 days
if engine.environmental_engine:
    inflation = WorldEvent(
        event_type=WorldEventType.INFLATION,
        start_day=90,
        duration_days=120,
        description="High inflation period"
    )
    engine.environmental_engine.add_event(inflation)

# Run simulation with inflation impact
engine.run_simulation()

# During inflation:
# - Expenses increase by 15%
# - Income only increases by 2%
# - Credit score pressure (-5 points)
# - Interest rates rise (+30%)

summary = engine.get_daily_summary()
print(f"Net Worth: ${summary['net_worth']}")
print(f"Active Events: {summary.get('environmental', {}).get('active_events', [])}")
```

### Scenario 3: Auto-Liquidation During Crisis

```python
from simulation_state import Asset, AssetType

# Setup with assets but low cash
inputs = SimulationInputs(
    initial_balances={"USD": Decimal("500.00")},  # Low starting cash
    initial_assets=[
        Asset("Emergency_Fund", AssetType.LIQUID, Decimal("2000.00")),
        Asset("Stocks", AssetType.YIELD_GENERATING, Decimal("5000.00")),
        Asset("Real_Estate", AssetType.ILLIQUID, Decimal("50000.00"))
    ],
    recurring_expenses=[
        RecurringEvent(EventType.EXPENSE, Decimal("2000.00"), 30, description="High expenses")
    ]
)

# Add economic crisis
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=90, enable_environmental_events=True)

if engine.environmental_engine:
    crisis = WorldEvent(
        event_type=WorldEventType.CRISIS,
        start_day=0,
        duration_days=90,
        description="Financial crisis"
    )
    engine.environmental_engine.add_event(crisis)

engine.run_simulation()

# Check auto-liquidations
state = engine.get_state()
print(f"Liquidations: {len(state.liquidation_history)}")
print(f"Remaining assets: {len(state.assets)}")
print(f"Final credit score: {state.credit_score.score}")

# During crisis:
# - Income drops 20%
# - Expenses increase 30%
# - Assets may be auto-liquidated
# - Credit score under severe pressure (-25 points)
```

### Scenario 4: Bull Market Wealth Building

```python
# Invest during bull market
inputs = SimulationInputs(
    initial_balances={"USD": Decimal("5000.00")},
    initial_assets=[
        Asset("Stock_Portfolio", AssetType.YIELD_GENERATING, Decimal("10000.00"))
    ],
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("4000.00"), 30)
    ]
)

engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=180, enable_environmental_events=True)

if engine.environmental_engine:
    bull_market = WorldEvent(
        event_type=WorldEventType.BULL_MARKET,
        start_day=0,
        duration_days=180,
        description="Strong bull market"
    )
    engine.environmental_engine.add_event(bull_market)

engine.run_simulation()

# During bull market:
# - Yields increase by 50%
# - Asset values increase by 25%
# - Credit scores improve (+3 points)
# - Low liquidation penalties (-15%)

print(f"Final Net Worth: ${engine.get_state().get_total_net_worth()}")
```

### Scenario 5: Scenario Branching (What-If Analysis)

```python
# Run base scenario
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation(snapshot_frequency=90)

base_worth = engine.get_state().get_total_net_worth()

# Branch 1: What if I save $10k more?
def add_savings(state):
    state.update_balance("USD", Decimal("10000.00"), "add")

savings_scenario = engine.branch_scenario(180, "high_savings", add_savings)

# Run branched scenario
for day in range(180, 366):
    savings_scenario.run_day(day)
    savings_scenario.state.advance_day()

savings_worth = savings_scenario.get_state().get_total_net_worth()

# Compare
print(f"Base scenario: ${base_worth}")
print(f"With extra savings: ${savings_worth}")
print(f"Difference: ${savings_worth - base_worth}")
```

---

## 📊 Example Results

**365-Day Simulation with Multiple Phases:**

```
Starting State:
  Net Worth: $123,000
  Credit Score: 700 (good)
  Cash: $5,000 USD + $1,000 EUR

Final State:
  Net Worth: $146,900 (+19.4%)
  Credit Score: 752 (excellent)
  Cash: $28,900 USD + $1,000 EUR
  On-time Payments: 24/24 (100%)

Performance:
  Events Processed: 100
  Snapshots Taken: 5
  Auto-Liquidations: 0
  Execution Time: 1.2 seconds
```

---

## 📚 Documentation

- 📘 **[Phase 1 Guide](README.md)** - Timeline & State Engine (this file)
- 📗 **[Phase 2 Guide](README_PHASE2.md)** - Advanced Features (1000+ lines)
- 📙 **[Phase 3 Summary](PHASE3_SUMMARY.md)** - Environmental Engine
- 🚀 **[Quick Start](QUICKSTART.md)** - Get started in 5 minutes
- 📚 **[File Index](INDEX.md)** - Complete file navigation
- 🤝 **[Contributing](CONTRIBUTING.md)** - How to contribute

---

## 🎯 Key Guarantees

### Determinism ✅
- Same seed → identical outputs
- Bit-exact reproducibility
- Fully testable and verifiable

### Precision ✅
- `decimal.Decimal` for all financial values
- No float drift
- Transaction-accurate calculations

### Performance ✅
- 365-day simulation: ~1.2s
- 10,000-day simulation: ~30s
- Efficient memory usage

---

## 🛠️ Installation & Setup

### From Source

```bash
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet
pip install -e ".[dev]"  # With dev dependencies
```

### From GitHub

```bash
pip install git+https://github.com/YOUR_USERNAME/future-wallet.git
```

### Verify Installation

```bash
# Run all tests
future-wallet-test

# Or manually
python test_engine.py && python test_phase2.py && python test_phase3.py

# Expected: 25/25 tests passing
```

---

## 🎨 Visualization

Generate charts from simulation results:

```bash
# Run simulation
python main.py run

# Visualize results
python tools/visualize_results.py simulation_results.json

# Save to file
python tools/visualize_results.py simulation_results.json my_chart.txt
```

---

## 🏗️ Architecture

```
┌────────────────────────────────────────────────────────┐
│              Simulation Engine V2                      │
│  ┌──────────────────────────────────────────────────┐ │
│  │    Environmental Engine (Phase 3)                │ │
│  │    • World Events • Global Multipliers           │ │
│  └──────────────────────────────────────────────────┘ │
│                        ↓                                │
│  ┌──────────────────────────────────────────────────┐ │
│  │         DAG Resolver (Phase 2)                   │ │
│  │  Currency → Income → Tax → Expense → Liquidation │ │
│  └──────────────────────────────────────────────────┘ │
│                        ↓                                │
│  ┌──────────────────────────────────────────────────┐ │
│  │      Simulation State (Phase 1+2+3)              │ │
│  │  • Balances • Assets • Credit • Tax • Metrics    │ │
│  └──────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

---

## 📖 API Reference

### Basic Simulation

```python
from simulation_engine_v2 import SimulationEngine, SimulationInputs

inputs = SimulationInputs(...)
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation(snapshot_frequency=30)

# Get results
final_worth = engine.get_state().get_total_net_worth()
credit_score = engine.get_state().credit_score.score
```

### With Environmental Events

```python
from environmental_engine import WorldEvent, WorldEventType

engine = SimulationEngine(..., enable_environmental_events=True)

# Add world event
engine.environmental_engine.add_event(
    WorldEvent(WorldEventType.INFLATION, start_day=30, duration_days=90)
)
```

### Scenario Branching

```python
# Branch from snapshot
branched = engine.branch_scenario(
    from_day=180,
    scenario_name="high_income",
    modifications=lambda state: state.update_balance("USD", Decimal("10000"), "add")
)
```

---

## 🧪 Testing

```bash
# Phase 1 tests (6 tests)
python test_engine.py

# Phase 2 tests (10 tests)
python test_phase2.py

# Phase 3 tests (9 tests)
python test_phase3.py

# Expected output: 25/25 tests passing ✅
```

---

## 📊 Project Status

| Phase | Status | Tests | Features |
|-------|--------|-------|----------|
| **Phase 1** | ✅ Complete | 6/6 | Timeline, State, Snapshots |
| **Phase 2** | ✅ Complete | 10/10 | DAG, Credit, Tax, Multi-Currency |
| **Phase 3** | ✅ Complete | 9/9 | World Events, Multipliers |
| **Total** | ✅ **Ready** | **25/25** | **All Features Implemented** |

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Areas for contribution:**
- Additional world event types
- Advanced tax models
- Visualization enhancements
- Performance optimizations
- Documentation improvements

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## 🏆 DATAFEST'26

Built for DATAFEST'26 with focus on:
- ✅ Deterministic execution
- ✅ Financial precision
- ✅ Production-ready code
- ✅ Comprehensive documentation
- ✅ Zero external dependencies

**All phases complete and tested!**

---

## 🔗 Links

- 📖 [Full Documentation](README_PHASE2.md)
- 🚀 [Quick Start Guide](QUICKSTART.md)
- 📋 [File Index](INDEX.md)
- 🐛 [Issue Tracker](https://github.com/YOUR_USERNAME/future-wallet/issues)
- 💬 [Discussions](https://github.com/YOUR_USERNAME/future-wallet/discussions)

---

**Made with ❤️ for DATAFEST'26**

[⭐ Star this repo](https://github.com/YOUR_USERNAME/future-wallet) | [🐛 Report Bug](https://github.com/YOUR_USERNAME/future-wallet/issues) | [💡 Request Feature](https://github.com/YOUR_USERNAME/future-wallet/issues)
