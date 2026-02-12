# Future Wallet - Phase 1: Timeline & State Engine

A deterministic financial simulation engine built for DATAFEST'26. This engine provides bit-exact, reproducible simulations of financial scenarios using precise decimal arithmetic.

## 🎯 Project Overview

Future Wallet is a deterministic financial simulation engine that models personal finances over time. Phase 1 implements the core timeline and state management system with the following guarantees:

- **Bit-exact determinism**: Identical seeds produce identical results
- **Precision arithmetic**: Uses `decimal.Decimal` for all financial calculations
- **Snapshot/Restore**: Time-travel to any saved state without divergence
- **Event-driven**: Processes income, expenses, assets, and liabilities
- **Metrics tracking**: Monitors Recovery Slope and Shock Clustering

## 📁 Project Structure

```
DataFest-VibeCode/
├── simulation_state.py    # Core state management and metrics
├── simulation_engine.py   # Daily ticker and event processing
├── main.py               # CLI interface and examples
├── requirements.txt      # Dependencies (standard library only)
└── README.md            # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- No external dependencies required (uses standard library only)

### Installation

```bash
# Clone or navigate to project directory
cd DataFest-VibeCode

# No pip install needed - uses only standard library!
```

### Running the Simulation

```bash
# Run standard simulation with example data
python main.py run

# Test determinism (runs simulation twice with same seed)
python main.py test-determinism

# Test snapshot/restore functionality
python main.py test-snapshot
```

## 🏗️ Architecture

### 1. SimulationState (`simulation_state.py`)

The core state container that tracks:

- **Balances**: Multi-currency account balances (USD, EUR, etc.)
- **Assets**: Holdings categorized as Liquid, Illiquid, or Yield-Generating
- **Metrics**: 
  - Recovery Slope: Tracks financial recovery after shocks
  - Shock Clustering: Identifies patterns in financial volatility
- **Metadata**: Current day and simulation seed

**Key Methods:**
- `take_snapshot()`: Creates immutable state copy
- `restore_snapshot()`: Restores to previous state
- `update_balance()`: Modifies currency balances
- `get_total_net_worth()`: Calculates total net worth

### 2. SimulationEngine (`simulation_engine.py`)

The daily ticker that processes financial events:

**Event Types:**
- `INCOME`: Regular or one-time income
- `EXPENSE`: Regular or one-time expenses
- `LIABILITY_PAYMENT`: Debt/loan payments
- `ASSET_PURCHASE`: Buying assets
- `ASSET_SALE`: Selling assets
- `YIELD_DISTRIBUTION`: Returns from yield-generating assets

**Key Features:**
- Deterministic event ordering
- Recurring event generation
- Liability schedule computation
- Snapshot management
- Metrics tracking

### 3. Main CLI (`main.py`)

Provides interface and examples:

- Standard simulation runner
- Determinism verification
- Snapshot/restore demonstration
- JSON export of results

## 💡 Usage Examples

### Basic Simulation

```python
from decimal import Decimal
from simulation_engine import SimulationEngine, SimulationInputs, RecurringEvent, EventType
from simulation_state import Asset, AssetType

# Define inputs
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

# Create and run simulation
engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=365)
engine.run_simulation(snapshot_frequency=30)

# Get results
final_state = engine.get_state()
print(f"Final net worth: ${final_state.get_total_net_worth()}")
```

### Snapshot and Restore

```python
# Create snapshots during simulation
engine.run_simulation(snapshot_frequency=30)

# Save current state
snapshot = engine.state.take_snapshot()

# ... do some operations ...

# Restore to saved state
engine.state.restore_snapshot(snapshot)

# Or restore to specific day
engine.restore_to_day(90)  # Restore to day 90
```

### Custom Event Processing

```python
def custom_income_processor(event: FinancialEvent) -> None:
    """Custom logic for income events."""
    # Apply tax withholding
    tax_rate = Decimal("0.20")
    net_income = event.amount * (1 - tax_rate)
    engine.state.update_balance(event.currency, net_income, "add")

# Override default processor
engine.event_processors[EventType.INCOME] = custom_income_processor
```

## 🔬 Determinism Guarantees

The engine provides **bit-exact determinism**:

1. **Seeded RNG**: All randomness uses `random.Random(seed)`
2. **Decimal Precision**: All money uses `decimal.Decimal` (no float drift)
3. **Deterministic Ordering**: Events sorted by type for consistent execution
4. **Deep Copying**: Snapshots use `deepcopy` for true immutability

**Verification:**
```bash
python main.py test-determinism
```

This runs the same simulation twice and verifies identical outputs.

## 📊 Metrics Tracking

### Recovery Slope

Measures the rate of financial recovery after shocks using linear regression over a rolling window (default: 30 days).

- Positive slope = recovering
- Negative slope = declining
- Zero slope = stable

### Shock Clustering

Tracks frequency of financial shocks (drops exceeding threshold) within a rolling window (default: 90 days).

- High score = frequent shocks (volatile period)
- Low score = stable period

## 🔧 Configuration

### Decimal Precision

Default precision is 28 decimal places:
```python
from decimal import getcontext
getcontext().prec = 28
```

### Metric Windows

Customize tracking windows:
```python
state.recovery_metrics.window_days = 60  # 60-day recovery window
state.shock_clustering.window_days = 120  # 120-day shock window
state.shock_clustering.shock_threshold = Decimal("0.10")  # 10% drop threshold
```

## 🎯 Next Phase: DAG Solver Integration

The engine is designed for easy integration with a Directed Acyclic Graph (DAG) solver for Phase 2:

**Modular Architecture:**
- Event processors are pluggable (see `event_processors` parameter)
- State is fully serializable for external solvers
- Deterministic execution ensures solver consistency

**Planned Integration Points:**
- Custom event processors for complex financial instruments
- External optimization for asset allocation
- Multi-scenario branching from snapshots

## 📝 Type Hints

All code includes comprehensive type hints for IDE support and type checking:

```bash
# Run mypy for type checking (optional)
pip install mypy
mypy simulation_state.py simulation_engine.py main.py
```

## 🧪 Testing

The project includes built-in tests:

```bash
# Test determinism
python main.py test-determinism

# Test snapshot/restore
python main.py test-snapshot

# Run standard simulation
python main.py run
```

## 📈 Output Format

Results are saved to `simulation_results.json`:

```json
{
  "final_state": {
    "seed": 42,
    "current_day": 365,
    "balances": {"USD": "45230.50"},
    "assets": {...},
    "recovery_metrics": {...},
    "shock_clustering": {...}
  },
  "daily_summary": {...},
  "total_events": 148,
  "snapshots_taken": 4
}
```

## 🤝 Contributing

This is a DATAFEST'26 project. For questions or contributions, please refer to the event guidelines.

## 📄 License

DATAFEST'26 - Educational/Competition Use

## 🏆 DATAFEST'26 Compliance

✅ Deterministic execution  
✅ Bit-exact reproducibility  
✅ Decimal precision (no float drift)  
✅ Snapshot/restore capability  
✅ Comprehensive type hints  
✅ Modular architecture for DAG integration  
✅ Structured input format  
✅ Metrics tracking (Recovery Slope, Shock Clustering)  
✅ CLI with debugging output  

---

**Built for DATAFEST'26** | Phase 1 Complete ✨
