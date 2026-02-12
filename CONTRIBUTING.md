# Contributing to Future Wallet

Thank you for your interest in contributing to Future Wallet! This document provides guidelines for contributing to the project.

## 🎯 Project Goals

Future Wallet is a deterministic financial simulation engine built for DATAFEST'26. The primary goals are:

1. **Bit-exact determinism**: Same seed = identical results
2. **Precision**: Use `decimal.Decimal` for all financial calculations
3. **Performance**: Efficient simulation of thousands of days
4. **Modularity**: Clean, testable, well-documented code

## 🔧 Development Setup

### Prerequisites

- Python 3.10 or higher
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/future-wallet.git
cd future-wallet

# No dependencies to install - uses standard library only!

# Run tests to verify setup
python test_engine.py
python test_phase2.py
```

## 🧪 Testing

Before submitting any changes, ensure all tests pass:

```bash
# Phase 1 tests (6 tests)
python test_engine.py

# Phase 2 tests (10 tests)
python test_phase2.py

# Run demos to verify functionality
python main.py run
python demo_phase2.py
```

**All tests must pass before submitting a PR.**

## 📝 Coding Standards

### Type Hints

All functions must include complete type hints:

```python
from decimal import Decimal
from typing import Dict, List, Optional

def calculate_tax(income: Decimal, brackets: List[tuple[Decimal, Decimal]]) -> Decimal:
    """Calculate progressive tax on income."""
    ...
```

### Decimal Precision

Always use `decimal.Decimal` for financial values:

```python
# ✅ Correct
balance = Decimal("1000.00")
tax = Decimal("0.15")

# ❌ Wrong
balance = 1000.0  # Float can cause precision drift
```

### Determinism

Ensure all randomness is seeded:

```python
import random

rng = random.Random(seed)  # ✅ Seeded RNG
value = rng.uniform(0, 1)

# ❌ Wrong - not deterministic
value = random.uniform(0, 1)
```

### Documentation

All classes and functions must have docstrings:

```python
def auto_liquidate(self, deficit: Decimal) -> Decimal:
    """
    Automatically liquidate assets to cover deficit.
    
    Priority: Liquid -> Yield-generating -> Illiquid (with 10% penalty)
    
    Args:
        deficit: Amount needed to cover (positive value)
        
    Returns:
        Amount successfully liquidated
    """
    ...
```

## 🌟 How to Contribute

### Reporting Bugs

Open an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Python version
- Minimal code example

### Suggesting Features

Open an issue with:
- Clear description of the feature
- Use case and motivation
- Proposed implementation approach
- Backward compatibility considerations

### Submitting Changes

1. **Fork the repository**

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow coding standards
   - Add tests for new functionality
   - Update documentation

4. **Run tests**
   ```bash
   python test_engine.py
   python test_phase2.py
   ```

5. **Commit your changes**
   ```bash
   git commit -m "Add feature: brief description"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a Pull Request**
   - Describe your changes
   - Reference any related issues
   - Ensure CI tests pass

## 🎨 Code Review Process

All submissions require review. We'll look for:

- ✅ All tests passing
- ✅ Code follows project standards
- ✅ Adequate test coverage
- ✅ Clear documentation
- ✅ Maintains determinism
- ✅ No breaking changes (or justified)

## 🔍 What to Contribute

### High Priority

- Additional asset types
- More sophisticated tax models
- Enhanced credit score algorithms
- Performance optimizations
- Additional metrics tracking
- Visualization tools

### Medium Priority

- Additional currency support
- Custom event types
- Data export formats
- Example scenarios
- Tutorial notebooks

### Documentation

- Usage examples
- Tutorial improvements
- API documentation
- Performance benchmarks

## 📜 License

By contributing to Future Wallet, you agree that your contributions will be licensed under the MIT License.

## 💬 Questions?

Open an issue with the `question` label, and we'll help you out!

---

**Thank you for contributing to Future Wallet!** 🚀
