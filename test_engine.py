"""
Future Wallet - Test Suite
Validates determinism, precision, and snapshot functionality.
"""

from decimal import Decimal
from simulation_state import SimulationState, Asset, AssetType
from simulation_engine import (
    SimulationEngine,
    SimulationInputs,
    RecurringEvent,
    FinancialEvent,
    Liability,
    EventType
)


def test_determinism() -> bool:
    """Test that simulations with identical seeds produce identical results."""
    print("Testing determinism...")
    
    seed = 12345
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("1000.00")},
        recurring_income=[
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("100.00"),
                frequency_days=7,
                description="Weekly income"
            )
        ],
        recurring_expenses=[
            RecurringEvent(
                event_type=EventType.EXPENSE,
                amount=Decimal("30.00"),
                frequency_days=7,
                description="Weekly expense"
            )
        ]
    )
    horizon = 100
    
    # Run simulation 1
    engine1 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=horizon)
    engine1.run_simulation()
    result1 = engine1.get_state().get_total_net_worth()
    
    # Run simulation 2
    engine2 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=horizon)
    engine2.run_simulation()
    result2 = engine2.get_state().get_total_net_worth()
    
    success = result1 == result2
    print(f"  Result 1: ${result1}")
    print(f"  Result 2: ${result2}")
    print(f"  Match: {success}")
    
    return success


def test_decimal_precision() -> bool:
    """Test that decimal arithmetic maintains precision."""
    print("\nTesting decimal precision...")
    
    state = SimulationState(seed=1, initial_balances={"USD": Decimal("0.00")})
    
    # Add many small amounts that would cause float drift
    for i in range(1000):
        state.update_balance("USD", Decimal("0.01"), "add")
    
    expected = Decimal("10.00")
    actual = state.get_balance("USD")
    
    success = actual == expected
    print(f"  Expected: ${expected}")
    print(f"  Actual: ${actual}")
    print(f"  Exact match: {success}")
    
    # Show float comparison for contrast
    float_result = sum(0.01 for _ in range(1000))
    print(f"  Float result: ${float_result} (demonstrates drift)")
    
    return success


def test_snapshot_restore() -> bool:
    """Test that snapshot/restore produces identical trajectories."""
    print("\nTesting snapshot/restore...")
    
    seed = 999
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("5000.00")},
        recurring_income=[
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("1000.00"),
                frequency_days=30,
                description="Monthly income"
            )
        ]
    )
    
    # Run simulation with snapshots
    engine1 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=100)
    engine1.run_simulation(snapshot_frequency=25)
    final1 = engine1.get_state().get_total_net_worth()
    
    # Create new engine, restore to day 50, continue
    engine2 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=100)
    engine2.run_simulation(snapshot_frequency=25)
    
    # Restore to day 50
    snapshot = engine2.get_snapshot(50)
    if snapshot:
        engine2.state.restore_snapshot(snapshot)
        
        # Continue from day 50 to 100
        for day in range(50, 101):
            engine2.run_day(day)
            engine2.state.advance_day()
        
        final2 = engine2.get_state().get_total_net_worth()
        
        success = final1 == final2
        print(f"  Direct path result: ${final1}")
        print(f"  Restored path result: ${final2}")
        print(f"  Match: {success}")
        
        return success
    else:
        print("  ERROR: Snapshot not found")
        return False


def test_asset_tracking() -> bool:
    """Test asset addition, removal, and net worth calculation."""
    print("\nTesting asset tracking...")
    
    state = SimulationState(
        seed=1,
        initial_balances={"USD": Decimal("1000.00")}
    )
    
    # Add assets
    asset1 = Asset(
        name="Savings",
        asset_type=AssetType.LIQUID,
        value=Decimal("5000.00"),
        currency="USD"
    )
    asset2 = Asset(
        name="Investment",
        asset_type=AssetType.YIELD_GENERATING,
        value=Decimal("10000.00"),
        currency="USD"
    )
    
    state.add_asset(asset1)
    state.add_asset(asset2)
    
    expected_net_worth = Decimal("16000.00")  # 1000 + 5000 + 10000
    actual_net_worth = state.get_total_net_worth()
    
    success = actual_net_worth == expected_net_worth
    print(f"  Expected net worth: ${expected_net_worth}")
    print(f"  Actual net worth: ${actual_net_worth}")
    print(f"  Match: {success}")
    
    # Test asset removal
    removed = state.remove_asset("Savings")
    new_net_worth = state.get_total_net_worth()
    expected_after_removal = Decimal("11000.00")
    
    removal_success = new_net_worth == expected_after_removal
    print(f"  After removing asset: ${new_net_worth}")
    print(f"  Removal correct: {removal_success}")
    
    return success and removal_success


def test_metrics() -> bool:
    """Test recovery metrics and shock clustering."""
    print("\nTesting metrics tracking...")
    
    state = SimulationState(seed=1, initial_balances={"USD": Decimal("1000.00")})
    
    # Simulate some changes
    changes = [
        Decimal("100.00"),   # Day 0: gain
        Decimal("50.00"),    # Day 1: gain
        Decimal("-200.00"),  # Day 2: shock!
        Decimal("30.00"),    # Day 3: recovery
        Decimal("40.00"),    # Day 4: recovery
        Decimal("50.00"),    # Day 5: recovery
    ]
    
    for day, change in enumerate(changes):
        state.current_day = day
        state.update_metrics(change)
    
    # Check recovery slope (should be positive after shock)
    slope = state.recovery_metrics.get_slope()
    print(f"  Recovery slope: {slope}")
    
    # Check shock clustering
    cluster_score = state.shock_clustering.get_cluster_score()
    print(f"  Shock cluster score: {cluster_score}")
    
    # Basic sanity checks
    success = len(state.recovery_metrics.daily_changes) == 6
    print(f"  Metrics recorded: {success}")
    
    return success


def test_liability_events() -> bool:
    """Test that liability payments are generated correctly."""
    print("\nTesting liability event generation...")
    
    liability = Liability(
        name="Test Loan",
        principal=Decimal("1000.00"),
        interest_rate=Decimal("0.05"),
        payment_amount=Decimal("100.00"),
        payment_frequency_days=30,
        start_day=0
    )
    
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("5000.00")},
        liabilities=[liability]
    )
    
    engine = SimulationEngine(seed=1, inputs=inputs, horizon_days=90)
    engine.run_simulation()
    
    # Count liability payment events
    liability_events = [
        e for e in engine.event_history 
        if e.event_type == EventType.LIABILITY_PAYMENT
    ]
    
    # Should have events on days 0, 30, 60, 90
    expected_count = 4
    actual_count = len(liability_events)
    
    success = actual_count == expected_count
    print(f"  Expected liability events: {expected_count}")
    print(f"  Actual liability events: {actual_count}")
    print(f"  Match: {success}")
    
    return success


def run_all_tests() -> None:
    """Run all test cases."""
    print("="*60)
    print("FUTURE WALLET - TEST SUITE")
    print("="*60)
    
    tests = [
        ("Determinism", test_determinism),
        ("Decimal Precision", test_decimal_precision),
        ("Snapshot/Restore", test_snapshot_restore),
        ("Asset Tracking", test_asset_tracking),
        ("Metrics Tracking", test_metrics),
        ("Liability Events", test_liability_events),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"  ERROR: {e}")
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
        print("\n*** All tests passed! ***")
        return True
    else:
        print(f"\n*** {total_tests - total_passed} test(s) failed ***")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
