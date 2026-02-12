# Future Wallet 💰

[![Tests](https://github.com/YOUR_USERNAME/future-wallet/workflows/Tests/badge.svg)](https://github.com/YOUR_USERNAME/future-wallet/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![DATAFEST'26](https://img.shields.io/badge/DATAFEST-2026-green.svg)](https://github.com/YOUR_USERNAME/future-wallet)

**A deterministic financial simulation engine for DATAFEST'26**

Simulate personal finances with bit-exact determinism, advanced features like DAG execution, auto-liquidation, credit scoring, progressive taxation, and multi-currency support.

## ✨ Features

### Phase 1: Timeline & State Engine ✅
- 🎯 **Deterministic Daily Ticker** - Bit-exact reproducibility
- 💰 **Decimal Precision** - No float drift with `decimal.Decimal`
- 📸 **Snapshot/Restore** - Time-travel to any simulation state
- 📊 **Metrics Tracking** - Recovery Slope & Shock Clustering
- ✅ **6/6 Tests Passing**

### Phase 2: Core Functional Layers ✅
- 🔄 **DAG Resolver** - Topological sort for dependency-aware execution
- 🏦 **Auto-Liquidation** - Intelligent asset selling (Liquid→Yield→Illiquid)
- 📈 **Credit Score Evolution** - Realistic credit tracking (300-850)
- 💸 **Progressive Taxation** - Transaction-time tax calculation
- 🌍 **Multi-Currency** - 5 currencies with deterministic exchange rates
- 🔀 **Scenario Branching** - Parallel what-if analysis
- ✅ **10/10 Tests Passing**

**Total: 16/16 Tests Passing** | **3,869 Lines of Code** | **Zero Dependencies**

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet

# No installation needed - uses Python standard library only!

# Run your first simulation
python main.py run

# Run comprehensive Phase 2 demo
python demo_phase2.py

# Verify installation
python test_engine.py && python test_phase2.py
```

**Full Quick Start Guide:** [QUICKSTART.md](QUICKSTART.md)

## 📊 Demo Results

**365-Day Simulation:**
```
Starting Net Worth: $123,000
Final Net Worth:    $146,900 (+19.4%)
Credit Score:       700 → 752 (excellent)
On-time Payments:   24/24 (100%)
Execution Time:     1.2 seconds
```

**Scenario Branching:**
```
Base Scenario:        $146,900
Conservative (+10k):  $156,900 (+6.81%)
Aggressive (liq RE):  $226,900 (+54.46%)
```

## 💻 Example Usage

```python
from decimal import Decimal
from simulation_engine_v2 import SimulationEngine, SimulationInputs, RecurringEvent, EventType

# Define financial scenario
inputs = SimulationInputs(
    initial_balances={"USD": Decimal("10000.00")},
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("5000.00"), 30, description="Salary")
    ],
    recurring_expenses=[
        RecurringEvent(EventType.EXPENSE, Decimal("1500.00"), 30, description="Rent")
    ]
)

# Run simulation
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation()

# Get results
state = engine.get_state()
print(f"Final Net Worth: ${state.get_total_net_worth()}")
print(f"Credit Score: {state.credit_score.score}")
```

**More Examples:** See [QUICKSTART.md](QUICKSTART.md)

## 📚 Documentation

- 📘 [Phase 1 Documentation](README.md) - Timeline & State Engine
- 📗 [Phase 2 Documentation](README_PHASE2.md) - Advanced Features (1000+ lines)
- 📙 [Quick Start Guide](QUICKSTART.md) - Get started in 5 minutes
- 📕 [File Index](INDEX.md) - Project structure
- 📄 [Implementation Summary](PHASE2_SUMMARY.md) - Technical details

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           Simulation Engine V2                  │
│  ┌─────────────────────────────────────────┐   │
│  │         DAG Resolver                    │   │
│  │  Currency → Income → Tax → Expense      │   │
│  │     ↓        ↓      ↓       ↓           │   │
│  │  Balance Check → Auto-Liquidation       │   │
│  │                  ↓                       │   │
│  │            Credit Update                │   │
│  └─────────────────────────────────────────┘   │
│                                                 │
│  ┌─────────────────────────────────────────┐   │
│  │      Simulation State                   │   │
│  │  • Balances (Multi-Currency)            │   │
│  │  • Assets (Liquid/Illiquid/Yield)       │   │
│  │  • Credit Score (300-850)               │   │
│  │  • Tax Brackets (Progressive)           │   │
│  │  • Exchange Rates (Deterministic)       │   │
│  │  • Metrics (Recovery/Shock)             │   │
│  └─────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

## 🧪 Testing

```bash
# Run all tests
python test_engine.py      # Phase 1 (6 tests)
python test_phase2.py      # Phase 2 (10 tests)

# Run demos
python main.py run         # Phase 1 demo
python demo_phase2.py      # Phase 2 comprehensive demo

# Verify determinism
python main.py test-determinism
```

**All 16 tests pass with 100% determinism guarantee.**

## 🎯 Key Guarantees

### Determinism
✅ Same seed → identical outputs  
✅ Bit-exact reproducibility  
✅ Testable and verifiable  

### Precision
✅ `decimal.Decimal` for all financial values  
✅ No float drift  
✅ Transaction-accurate  

### Performance
✅ 365-day simulation: ~1.2s  
✅ 10,000-day simulation: ~30s  
✅ Memory efficient  

## 🌟 Advanced Features

### DAG Execution
```python
# Visualize execution order
engine.run_day(30, visualize_dag=True)
print(engine.dag_visualizations[30])
```

### Auto-Liquidation
```python
# Automatically sells assets on deficit
# Priority: Liquid → Yield-Generating → Illiquid (10% penalty)
state.auto_liquidate(deficit=Decimal("5000"))
```

### Scenario Branching
```python
# Create parallel scenarios
branched = engine.branch_scenario(
    from_day=180,
    scenario_name="high_savings",
    modifications=lambda state: state.update_balance("USD", Decimal("10000"), "add")
)
```

### Multi-Currency
```python
# Deterministic exchange rates
state.exchange_rate_manager.update_rates(day=10)
rate = state.exchange_rate_manager.get_rate("USD", "EUR")
state.convert_balance(Decimal("100"), "USD", "EUR")
```

## 📦 Project Structure

```
future-wallet/
├── Phase 1: Core Engine
│   ├── simulation_state.py       # State management
│   ├── simulation_engine.py      # Linear execution
│   ├── test_engine.py            # Phase 1 tests
│   └── main.py                   # CLI & demos
│
├── Phase 2: Advanced Features
│   ├── dag_resolver.py           # Topological sort
│   ├── simulation_engine_v2.py   # DAG execution
│   ├── test_phase2.py            # Phase 2 tests
│   └── demo_phase2.py            # Comprehensive demo
│
├── Documentation
│   ├── README.md                 # Phase 1 docs
│   ├── README_PHASE2.md          # Phase 2 docs
│   ├── QUICKSTART.md             # Quick start
│   ├── INDEX.md                  # File index
│   └── PHASE2_SUMMARY.md         # Implementation
│
├── Configuration
│   ├── requirements.txt          # No dependencies!
│   ├── example_config.json       # Example inputs
│   └── .gitignore               # Git config
│
└── GitHub
    ├── LICENSE                   # MIT License
    ├── CONTRIBUTING.md           # Contribution guide
    └── .github/workflows/        # CI/CD
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Areas for contribution:**
- Additional asset types
- Enhanced tax models
- Visualization tools
- Performance optimizations
- Documentation improvements

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 🏆 DATAFEST'26

**Status:** Phase 1 & 2 Complete ✅

This project was built for DATAFEST'26 as a deterministic financial simulation engine.

- ✅ Phase 1: Timeline & State Engine (6/6 tests)
- ✅ Phase 2: Core Functional Layers (10/10 tests)
- 🚀 Ready for Phase 3 integration

## 📞 Support

- 📖 [Documentation](README_PHASE2.md)
- 🐛 [Issue Tracker](https://github.com/YOUR_USERNAME/future-wallet/issues)
- 💬 [Discussions](https://github.com/YOUR_USERNAME/future-wallet/discussions)

## 🙏 Acknowledgments

Built for DATAFEST'26 with focus on:
- Deterministic execution
- Financial precision
- Production-ready code
- Comprehensive documentation

---

**Made with ❤️ for DATAFEST'26**

[⭐ Star this repo](https://github.com/YOUR_USERNAME/future-wallet) | [🐛 Report Bug](https://github.com/YOUR_USERNAME/future-wallet/issues) | [💡 Request Feature](https://github.com/YOUR_USERNAME/future-wallet/issues)
