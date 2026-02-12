"""
Future Wallet - Phase 3 Test Suite
Tests environmental engine, world events, and global multipliers.
"""

from decimal import Decimal
from environmental_engine import (
    EnvironmentalEngine,
    GlobalMultiplier,
    WorldEvent,
    WorldEventType
)
from simulation_engine_v2 import SimulationEngine, SimulationInputs, RecurringEvent, EventType


def test_global_multiplier() -> bool:
    """Test GlobalMultiplier basic functionality."""
    print("Testing GlobalMultiplier...")
    
    multiplier = GlobalMultiplier(
        income_multiplier=Decimal("1.5"),
        expense_multiplier=Decimal("0.8"),
        tax_multiplier=Decimal("1.2")
    )
    
    # Test income
    income = Decimal("1000")
    adjusted_income = multiplier.apply_to_income(income)
    expected_income = Decimal("1500")
    
    # Test expense
    expense = Decimal("500")
    adjusted_expense = multiplier.apply_to_expense(expense)
    expected_expense = Decimal("400")
    
    # Test tax
    tax = Decimal("100")
    adjusted_tax = multiplier.apply_to_tax(tax)
    expected_tax = Decimal("120")
    
    success = (
        adjusted_income == expected_income and
        adjusted_expense == expected_expense and
        adjusted_tax == expected_tax
    )
    
    print(f"  Income: ${income} -> ${adjusted_income} (expected ${expected_income})")
    print(f"  Expense: ${expense} -> ${adjusted_expense} (expected ${expected_expense})")
    print(f"  Tax: ${tax} -> ${adjusted_tax} (expected ${expected_tax})")
    print(f"  Success: {success}")
    
    return success


def test_global_multiplier_serialization() -> bool:
    """Test GlobalMultiplier serialization."""
    print("\nTesting GlobalMultiplier serialization...")
    
    original = GlobalMultiplier(
        income_multiplier=Decimal("1.15"),
        expense_multiplier=Decimal("0.95"),
        yield_multiplier=Decimal("1.3")
    )
    
    # Serialize
    data = original.to_dict()
    
    # Deserialize
    restored = GlobalMultiplier.from_dict(data)
    
    success = (
        restored.income_multiplier == original.income_multiplier and
        restored.expense_multiplier == original.expense_multiplier and
        restored.yield_multiplier == original.yield_multiplier
    )
    
    print(f"  Original income multiplier: {original.income_multiplier}")
    print(f"  Restored income multiplier: {restored.income_multiplier}")
    print(f"  Match: {success}")
    
    return success


def test_world_event() -> bool:
    """Test WorldEvent functionality."""
    print("\nTesting WorldEvent...")
    
    event = WorldEvent(
        event_type=WorldEventType.INFLATION,
        start_day=10,
        duration_days=90,
        description="High inflation period"
    )
    
    # Test active status
    tests = [
        (5, False),   # Before event
        (10, True),   # Start day
        (50, True),   # During event
        (99, True),   # Last day
        (100, False), # After event
    ]
    
    success = True
    for day, expected_active in tests:
        actual_active = event.is_active(day)
        if actual_active != expected_active:
            success = False
            print(f"  Day {day}: Expected {expected_active}, got {actual_active}")
    
    print(f"  Event active check: {success}")
    
    # Test days remaining
    days_remaining_50 = event.days_remaining(50)
    expected_remaining = 50  # 100 - 50 = 50 days left
    
    success = success and (days_remaining_50 == expected_remaining)
    print(f"  Days remaining at day 50: {days_remaining_50} (expected {expected_remaining})")
    print(f"  Success: {success}")
    
    return success


def test_environmental_engine() -> bool:
    """Test EnvironmentalEngine initialization and updates."""
    print("\nTesting EnvironmentalEngine...")
    
    engine = EnvironmentalEngine(seed=42)
    
    # Add inflation event
    event = WorldEvent(
        event_type=WorldEventType.INFLATION,
        start_day=0,
        duration_days=30,
        description="Inflation period"
    )
    engine.add_event(event)
    
    # Update multipliers for day 10 (during inflation)
    engine.update_multipliers(10)
    
    multipliers = engine.get_current_multipliers()
    
    # Inflation should increase expenses more than income
    success = (
        multipliers.expense_multiplier > Decimal("1.0") and
        multipliers.expense_multiplier > multipliers.income_multiplier
    )
    
    print(f"  Income multiplier during inflation: {multipliers.income_multiplier}")
    print(f"  Expense multiplier during inflation: {multipliers.expense_multiplier}")
    print(f"  Expenses increase more than income: {success}")
    
    # Update for day 40 (after inflation)
    engine.update_multipliers(40)
    post_multipliers = engine.get_current_multipliers()
    
    # Should return to normal
    post_success = (
        post_multipliers.income_multiplier == Decimal("1.0") and
        post_multipliers.expense_multiplier == Decimal("1.0")
    )
    
    print(f"  After event - income multiplier: {post_multipliers.income_multiplier}")
    print(f"  After event - expense multiplier: {post_multipliers.expense_multiplier}")
    print(f"  Returned to normal: {post_success}")
    
    return success and post_success


def test_environmental_engine_serialization() -> bool:
    """Test EnvironmentalEngine serialization."""
    print("\nTesting EnvironmentalEngine serialization...")
    
    original = EnvironmentalEngine(seed=123)
    
    # Add some events
    original.add_event(WorldEvent(
        event_type=WorldEventType.BOOM,
        start_day=10,
        duration_days=60,
        description="Economic boom"
    ))
    
    original.update_multipliers(20)
    
    # Serialize
    data = original.to_dict()
    
    # Deserialize
    restored = EnvironmentalEngine.from_dict(data)
    
    success = (
        restored.seed == original.seed and
        len(restored.active_events) == len(original.active_events) and
        restored.current_multipliers.income_multiplier == original.current_multipliers.income_multiplier
    )
    
    print(f"  Original seed: {original.seed}")
    print(f"  Restored seed: {restored.seed}")
    print(f"  Active events match: {len(restored.active_events) == len(original.active_events)}")
    print(f"  Success: {success}")
    
    return success


def test_random_event_generation() -> bool:
    """Test random event generation is deterministic."""
    print("\nTesting random event generation...")
    
    engine1 = EnvironmentalEngine(seed=999)
    engine2 = EnvironmentalEngine(seed=999)
    
    event1 = engine1.generate_random_event(day=0, duration_days=90)
    event2 = engine2.generate_random_event(day=0, duration_days=90)
    
    success = (
        event1.event_type == event2.event_type and
        event1.start_day == event2.start_day and
        event1.duration_days == event2.duration_days
    )
    
    print(f"  Event 1 type: {event1.event_type.value}")
    print(f"  Event 2 type: {event2.event_type.value}")
    print(f"  Match: {success}")
    
    return success


def test_simulation_with_environmental_engine() -> bool:
    """Test simulation with environmental events enabled."""
    print("\nTesting simulation with environmental engine...")
    
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("10000")},
        recurring_income=[
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("1000"),
                frequency_days=30,
                description="Salary"
            )
        ],
        recurring_expenses=[
            RecurringEvent(
                event_type=EventType.EXPENSE,
                amount=Decimal("500"),
                frequency_days=30,
                description="Expenses"
            )
        ]
    )
    
    # Run without environmental events
    engine_normal = SimulationEngine(
        seed=42,
        inputs=inputs,
        horizon_days=90,
        enable_environmental_events=False
    )
    engine_normal.run_simulation()
    result_normal = engine_normal.get_state().get_total_net_worth()
    
    # Run with environmental events (inflation)
    engine_env = SimulationEngine(
        seed=42,
        inputs=inputs,
        horizon_days=90,
        enable_environmental_events=True
    )
    
    # Add inflation event
    if engine_env.environmental_engine:
        inflation = WorldEvent(
            event_type=WorldEventType.INFLATION,
            start_day=0,
            duration_days=90,
            description="High inflation"
        )
        engine_env.environmental_engine.add_event(inflation)
    
    engine_env.run_simulation()
    result_env = engine_env.get_state().get_total_net_worth()
    
    # With inflation, expenses increase more than income
    # So net worth should be lower
    success = result_env < result_normal
    
    print(f"  Normal simulation net worth: ${result_normal}")
    print(f"  With inflation net worth: ${result_env}")
    print(f"  Inflation reduces net worth: {success}")
    
    return success


def test_multiple_simultaneous_events() -> bool:
    """Test handling multiple simultaneous events."""
    print("\nTesting multiple simultaneous events...")
    
    engine = EnvironmentalEngine(seed=42)
    
    # Add overlapping events
    engine.add_event(WorldEvent(
        event_type=WorldEventType.INFLATION,
        start_day=0,
        duration_days=60,
        description="Inflation"
    ))
    
    engine.add_event(WorldEvent(
        event_type=WorldEventType.BEAR_MARKET,
        start_day=30,
        duration_days=60,
        description="Bear market"
    ))
    
    # At day 45, both events are active
    engine.update_multipliers(45)
    
    active = engine.get_active_events()
    multipliers = engine.get_current_multipliers()
    
    success = (
        len(active) == 2 and
        multipliers.expense_multiplier > Decimal("1.0")  # Inflation effect
    )
    
    print(f"  Active events at day 45: {len(active)}")
    print(f"  Expense multiplier: {multipliers.expense_multiplier}")
    print(f"  Success: {success}")
    
    return success


def test_event_summary() -> bool:
    """Test event summary generation."""
    print("\nTesting event summary...")
    
    engine = EnvironmentalEngine(seed=42)
    
    engine.add_event(WorldEvent(
        event_type=WorldEventType.BOOM,
        start_day=0,
        duration_days=30,
        description="Economic boom"
    ))
    
    engine.update_multipliers(15)
    summary = engine.get_event_summary(15)
    
    success = (
        "day" in summary and
        "active_events" in summary and
        "multipliers" in summary and
        len(summary["active_events"]) == 1
    )
    
    print(f"  Summary keys: {list(summary.keys())}")
    print(f"  Active events: {len(summary['active_events'])}")
    print(f"  Success: {success}")
    
    return success


def run_all_tests() -> None:
    """Run all Phase 3 test cases."""
    print("="*60)
    print("FUTURE WALLET - PHASE 3 TEST SUITE")
    print("="*60)
    
    tests = [
        ("GlobalMultiplier", test_global_multiplier),
        ("GlobalMultiplier Serialization", test_global_multiplier_serialization),
        ("WorldEvent", test_world_event),
        ("EnvironmentalEngine", test_environmental_engine),
        ("EnvironmentalEngine Serialization", test_environmental_engine_serialization),
        ("Random Event Generation", test_random_event_generation),
        ("Simulation Integration", test_simulation_with_environmental_engine),
        ("Multiple Simultaneous Events", test_multiple_simultaneous_events),
        ("Event Summary", test_event_summary),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST RESULTS")
    print("="*60)
    
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status:8} | {name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print("="*60)
    print(f"Passed: {total_passed}/{total_tests}")
    
    if total_passed == total_tests:
        print("\n*** All Phase 3 tests passed! ***")
        return True
    else:
        print(f"\n*** {total_tests - total_passed} test(s) failed ***")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
