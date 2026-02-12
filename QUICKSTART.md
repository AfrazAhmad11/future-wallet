# Future Wallet - Quick Start Guide

Get started with Future Wallet in under 5 minutes!

## ⚡ Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet

# No dependencies to install - uses Python standard library only!
```

**Requirements:** Python 3.10+

## 🚀 Run Your First Simulation

### Option 1: Run Built-in Demo

```bash
# Phase 1 demo (basic simulation)
python main.py run

# Phase 2 demo (with all advanced features)
python demo_phase2.py
```

### Option 2: Quick Custom Simulation

Create a file `my_simulation.py`:

```python
from decimal import Decimal
from simulation_engine_v2 import SimulationEngine, SimulationInputs, RecurringEvent, EventType

# Define your financial scenario
inputs = SimulationInputs(
    initial_balances={"USD": Decimal("10000.00")},
    recurring_income=[
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("5000.00"),
            frequency_days=30,
            description="Monthly Salary"
        )
    ],
    recurring_expenses=[
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("1500.00"),
            frequency_days=30,
            description="Rent"
        )
    ]
)

# Run simulation
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation()

# Get results
final_state = engine.get_state()
print(f"Starting: $10,000")
print(f"Final: ${final_state.get_total_net_worth()}")
print(f"Credit Score: {final_state.credit_score.score}")
```

Run it:
```bash
python my_simulation.py
```

## ✅ Verify Installation

```bash
# Run test suite (should see 16/16 passing)
python test_engine.py
python test_phase2.py
```

## 📊 Example Scenarios

### Scenario 1: Emergency Fund Builder

```python
from decimal import Decimal
from simulation_state import Asset, AssetType
from simulation_engine_v2 import *

inputs = SimulationInputs(
    initial_balances={"USD": Decimal("1000.00")},
    initial_assets=[
        Asset("Emergency Fund", AssetType.LIQUID, Decimal("0.00"))
    ],
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("4000.00"), 30, description="Salary")
    ],
    recurring_expenses=[
        RecurringEvent(EventType.EXPENSE, Decimal("2000.00"), 30, description="Living Expenses"),
        RecurringEvent(EventType.EXPENSE, Decimal("500.00"), 30, description="Emergency Fund Contribution")
    ]
)

engine = SimulationEngine(seed=1, inputs=inputs, horizon_days=365)
engine.run_simulation()
print(f"Emergency fund after 1 year: ${engine.get_state().get_balance('USD')}")
```

### Scenario 2: Debt Payoff Plan

```python
from simulation_engine_v2 import Liability

inputs = SimulationInputs(
    initial_balances={"USD": Decimal("5000.00")},
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("6000.00"), 30)
    ],
    recurring_expenses=[
        RecurringEvent(EventType.EXPENSE, Decimal("2500.00"), 30)
    ],
    liabilities=[
        Liability("Credit Card", Decimal("5000.00"), Decimal("0.18"), Decimal("500.00"), 30)
    ]
)

engine = SimulationEngine(seed=2, inputs=inputs, horizon_days=365)
engine.run_simulation()
print(f"Credit Score: {engine.get_state().credit_score.score}")
```

### Scenario 3: Multi-Currency Portfolio

```python
inputs = SimulationInputs(
    initial_balances={
        "USD": Decimal("10000.00"),
        "EUR": Decimal("5000.00")
    },
    recurring_income=[
        RecurringEvent(EventType.INCOME, Decimal("3000.00"), 30, currency="EUR"),
        RecurringEvent(EventType.INCOME, Decimal("2000.00"), 30, currency="USD")
    ]
)

engine = SimulationEngine(seed=3, inputs=inputs, horizon_days=180)
engine.run_simulation()

state = engine.get_state()
print(f"USD: ${state.get_balance('USD')}")
print(f"EUR: €{state.get_balance('EUR')}")
print(f"Exchange rate: {state.exchange_rate_manager.get_rate('USD', 'EUR')}")
```

## 🎯 What-If Analysis (Scenario Branching)

```python
# Run base scenario
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation(snapshot_frequency=90)

base_result = engine.get_state().get_total_net_worth()

# Branch to "what if I got a raise?" scenario
def apply_raise(state):
    state.update_balance("USD", Decimal("5000.00"), "add")

scenario = engine.branch_scenario(
    from_day=180,
    scenario_name="raise_scenario",
    modifications=apply_raise
)

# Continue scenario
for day in range(180, 366):
    scenario.run_day(day)
    scenario.state.advance_day()

print(f"Without raise: ${base_result}")
print(f"With raise: ${scenario.get_state().get_total_net_worth()}")
```

## 📚 Next Steps

1. **Read the Full Documentation**
   - [README.md](README.md) - Phase 1 features
   - [README_PHASE2.md](README_PHASE2.md) - Phase 2 features
   - [INDEX.md](INDEX.md) - File navigation

2. **Explore Examples**
   - `main.py` - Phase 1 examples
   - `demo_phase2.py` - Phase 2 comprehensive demo
   - `example_config.json` - JSON configuration template

3. **Understand the Architecture**
   - `simulation_state.py` - State management
   - `simulation_engine_v2.py` - Execution engine
   - `dag_resolver.py` - Dependency resolution

## 🆘 Common Issues

### "ModuleNotFoundError"
Make sure you're in the project directory:
```bash
cd future-wallet
python main.py run
```

### "Decimal precision errors"
Always use `Decimal("100.00")` not `Decimal(100.0)` or `100.0`

### "Tests failing"
Ensure Python 3.10+:
```bash
python --version
```

## 💡 Pro Tips

1. **Use consistent seeds** for reproducible results
2. **Always use Decimal** for money values
3. **Take snapshots** for time-travel debugging
4. **Visualize DAG** to understand execution order
5. **Branch scenarios** for what-if analysis

## 🤝 Get Help

- Open an [Issue](https://github.com/YOUR_USERNAME/future-wallet/issues)
- Read [CONTRIBUTING.md](CONTRIBUTING.md)
- Check [documentation](README_PHASE2.md)

---

**Happy Simulating!** 🚀
