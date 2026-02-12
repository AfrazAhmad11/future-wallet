"""
Future Wallet - Phase 2 Test Suite
Tests DAG resolver, auto-liquidation, credit/tax, multi-currency, and branching.
"""

from decimal import Decimal
from simulation_state import SimulationState, Asset, AssetType, CreditScore, TaxBracket
from simulation_engine_v2 import (
    SimulationEngine,
    SimulationInputs,
    RecurringEvent,
    FinancialEvent,
    Liability,
    EventType
)
from dag_resolver import DAGResolver, DAGNode, NodeType


def test_dag_resolver() -> bool:
    """Test DAG topological sort and cycle detection."""
    print("Testing DAG resolver...")
    
    dag = DAGResolver()
    
    # Create nodes with dependencies
    # income -> tax -> expense -> balance_check -> credit
    dag.add_node(DAGNode(
        node_id="income",
        node_type=NodeType.INCOME,
        executor=lambda: "income_executed",
        dependencies=set(),
        priority=10
    ))
    
    dag.add_node(DAGNode(
        node_id="tax",
        node_type=NodeType.TAX,
        executor=lambda: "tax_executed",
        dependencies={"income"},
        priority=20
    ))
    
    dag.add_node(DAGNode(
        node_id="expense",
        node_type=NodeType.EXPENSE,
        executor=lambda: "expense_executed",
        dependencies={"tax"},
        priority=30
    ))
    
    dag.add_node(DAGNode(
        node_id="balance_check",
        node_type=NodeType.BALANCE_CHECK,
        executor=lambda: "balance_executed",
        dependencies={"expense"},
        priority=40
    ))
    
    dag.add_node(DAGNode(
        node_id="credit",
        node_type=NodeType.CREDIT_UPDATE,
        executor=lambda: "credit_executed",
        dependencies={"balance_check"},
        priority=50
    ))
    
    # Resolve and check order
    execution_order = dag.get_execution_order()
    expected_order = ["income", "tax", "expense", "balance_check", "credit"]
    
    success = execution_order == expected_order
    print(f"  Execution order: {execution_order}")
    print(f"  Expected order: {expected_order}")
    print(f"  Match: {success}")
    
    # Test visualization
    viz = dag.visualize()
    print(f"  Visualization generated: {len(viz) > 0}")
    
    return success


def test_cycle_detection() -> bool:
    """Test that DAG detects cycles."""
    print("\nTesting cycle detection...")
    
    dag = DAGResolver()
    
    # Create circular dependency: A -> B -> C -> A
    dag.add_node(DAGNode(
        node_id="A",
        node_type=NodeType.INCOME,
        executor=lambda: None,
        dependencies={"C"}
    ))
    
    dag.add_node(DAGNode(
        node_id="B",
        node_type=NodeType.TAX,
        executor=lambda: None,
        dependencies={"A"}
    ))
    
    dag.add_node(DAGNode(
        node_id="C",
        node_type=NodeType.EXPENSE,
        executor=lambda: None,
        dependencies={"B"}
    ))
    
    # Should raise ValueError
    try:
        dag.resolve()
        print("  ERROR: Cycle not detected!")
        return False
    except ValueError as e:
        print(f"  Cycle detected: {str(e)}")
        return True


def test_auto_liquidation() -> bool:
    """Test auto-liquidation with priority order."""
    print("\nTesting auto-liquidation...")
    
    state = SimulationState(
        seed=1,
        initial_balances={"USD": Decimal("100.00")}
    )
    
    # Add assets of different types
    state.add_asset(Asset(
        name="Cash_Equivalent",
        asset_type=AssetType.LIQUID,
        value=Decimal("500.00"),
        currency="USD"
    ))
    
    state.add_asset(Asset(
        name="Bonds",
        asset_type=AssetType.YIELD_GENERATING,
        value=Decimal("1000.00"),
        currency="USD"
    ))
    
    state.add_asset(Asset(
        name="Real_Estate",
        asset_type=AssetType.ILLIQUID,
        value=Decimal("10000.00"),
        currency="USD"
    ))
    
    # Create deficit
    deficit = Decimal("800.00")
    liquidated = state.auto_liquidate(deficit)
    
    # Should liquidate liquid first (500), then yield-generating (300)
    print(f"  Deficit: ${deficit}")
    print(f"  Liquidated: ${liquidated}")
    print(f"  Remaining assets: {len(state.assets)}")
    print(f"  Assets: {list(state.assets.keys())}")
    
    # Should still have Real_Estate (illiquid)
    # Should have liquidated Cash_Equivalent completely
    # Should have partially liquidated Bonds
    
    success = (
        "Real_Estate" in state.assets and
        "Cash_Equivalent" not in state.assets and
        liquidated >= deficit
    )
    
    print(f"  Success: {success}")
    
    return success


def test_illiquid_penalty() -> bool:
    """Test that illiquid assets incur 10% penalty."""
    print("\nTesting illiquid asset penalty...")
    
    state = SimulationState(
        seed=1,
        initial_balances={"USD": Decimal("0.00")}
    )
    
    # Add only illiquid asset
    state.add_asset(Asset(
        name="Property",
        asset_type=AssetType.ILLIQUID,
        value=Decimal("1000.00"),
        currency="USD"
    ))
    
    # Liquidate all
    deficit = Decimal("1000.00")
    liquidated = state.auto_liquidate(deficit)
    
    # Should get 900 after 10% penalty
    expected = Decimal("900.00")
    success = liquidated == expected
    
    print(f"  Asset value: $1000.00")
    print(f"  Liquidated: ${liquidated}")
    print(f"  Expected (with 10% penalty): ${expected}")
    print(f"  Match: {success}")
    
    return success


def test_credit_score() -> bool:
    """Test credit score evolution."""
    print("\nTesting credit score evolution...")
    
    credit = CreditScore(score=Decimal("700"))
    
    # Record on-time payments
    for _ in range(5):
        credit.record_payment(on_time=True)
    
    score_after_good = credit.score
    print(f"  Starting score: 700")
    print(f"  After 5 on-time payments: {score_after_good}")
    
    # Record missed payment
    credit.record_payment(on_time=False)
    score_after_bad = credit.score
    print(f"  After 1 missed payment: {score_after_bad}")
    
    # Score should increase with good payments, decrease with bad
    success = score_after_good > Decimal("700") and score_after_bad < score_after_good
    
    print(f"  Score improved with good payments: {score_after_good > Decimal('700')}")
    print(f"  Score decreased with missed payment: {score_after_bad < score_after_good}")
    print(f"  Success: {success}")
    
    return success


def test_progressive_tax() -> bool:
    """Test progressive tax brackets."""
    print("\nTesting progressive taxation...")
    
    tax_bracket = TaxBracket()
    
    # Test different income levels
    incomes = [
        Decimal("5000"),   # All in 10% bracket
        Decimal("50000"),  # Spans multiple brackets
        Decimal("250000")  # High income
    ]
    
    for income in incomes:
        tax = tax_bracket.calculate_tax(income)
        effective_rate = tax_bracket.get_effective_rate(income)
        print(f"  Income: ${income:>8}, Tax: ${tax:>8.2f}, Effective rate: {effective_rate*100:>5.2f}%")
    
    # Verify tax is progressive (higher income = higher effective rate)
    rates = [tax_bracket.get_effective_rate(inc) for inc in incomes]
    progressive = all(rates[i] < rates[i+1] for i in range(len(rates)-1))
    
    print(f"  Tax is progressive: {progressive}")
    
    return progressive


def test_multi_currency() -> bool:
    """Test multi-currency with exchange rates."""
    print("\nTesting multi-currency exchange...")
    
    state = SimulationState(
        seed=42,
        initial_balances={"USD": Decimal("1000.00"), "EUR": Decimal("0.00")}
    )
    
    # Update rates for day 0
    state.exchange_rate_manager.update_rates(0)
    
    # Get exchange rate
    rate = state.exchange_rate_manager.get_rate("USD", "EUR")
    print(f"  USD to EUR rate: {rate}")
    
    # Convert $100 to EUR
    state.convert_balance(Decimal("100.00"), "USD", "EUR")
    
    usd_balance = state.get_balance("USD")
    eur_balance = state.get_balance("EUR")
    
    print(f"  After converting $100 to EUR:")
    print(f"    USD balance: ${usd_balance}")
    print(f"    EUR balance: €{eur_balance}")
    
    success = usd_balance == Decimal("900.00") and eur_balance > 0
    
    print(f"  Success: {success}")
    
    return success


def test_exchange_rate_determinism() -> bool:
    """Test that exchange rates are deterministic."""
    print("\nTesting exchange rate determinism...")
    
    state1 = SimulationState(seed=123, initial_balances={"USD": Decimal("0")})
    state2 = SimulationState(seed=123, initial_balances={"USD": Decimal("0")})
    
    # Update for same day
    state1.exchange_rate_manager.update_rates(10)
    state2.exchange_rate_manager.update_rates(10)
    
    rate1 = state1.exchange_rate_manager.get_rate("USD", "EUR")
    rate2 = state2.exchange_rate_manager.get_rate("USD", "EUR")
    
    success = rate1 == rate2
    
    print(f"  Rate 1: {rate1}")
    print(f"  Rate 2: {rate2}")
    print(f"  Match: {success}")
    
    return success


def test_scenario_branching() -> bool:
    """Test scenario branching from snapshot."""
    print("\nTesting scenario branching...")
    
    # Create base simulation
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("1000.00")},
        recurring_income=[
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("100.00"),
                frequency_days=10,
                description="Income"
            )
        ]
    )
    
    engine = SimulationEngine(seed=42, inputs=inputs, horizon_days=50)
    engine.run_simulation(snapshot_frequency=25)
    
    base_result = engine.get_state().get_total_net_worth()
    print(f"  Base scenario final net worth: ${base_result}")
    
    # Branch at day 25 with increased income
    def increase_income(state: SimulationState) -> None:
        state.update_balance("USD", Decimal("5000.00"), "add")
    
    branched = engine.branch_scenario(25, "high_income", increase_income)
    
    # Continue branched scenario
    for day in range(25, 51):
        branched.run_day(day)
        branched.state.advance_day()
    
    branched_result = branched.get_state().get_total_net_worth()
    print(f"  Branched scenario final net worth: ${branched_result}")
    
    # Branched should have higher net worth
    success = branched_result > base_result
    
    print(f"  Branched scenario has higher net worth: {success}")
    
    return success


def test_dag_in_simulation() -> bool:
    """Test that simulation uses DAG execution."""
    print("\nTesting DAG execution in simulation...")
    
    inputs = SimulationInputs(
        initial_balances={"USD": Decimal("100.00")},
        recurring_income=[
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("1000.00"),
                frequency_days=30,
                description="Salary"
            )
        ],
        recurring_expenses=[
            RecurringEvent(
                event_type=EventType.EXPENSE,
                amount=Decimal("50.00"),
                frequency_days=30,
                description="Expense"
            )
        ]
    )
    
    engine = SimulationEngine(seed=1, inputs=inputs, horizon_days=30)
    
    # Run day 30 with DAG visualization
    engine.run_day(30, visualize_dag=True)
    
    # Check that DAG was created
    success = 30 in engine.dag_visualizations
    
    if success:
        print("  DAG visualization:")
        print(engine.dag_visualizations[30])
    
    return success


def run_all_tests() -> None:
    """Run all Phase 2 test cases."""
    print("="*60)
    print("FUTURE WALLET - PHASE 2 TEST SUITE")
    print("="*60)
    
    tests = [
        ("DAG Resolver", test_dag_resolver),
        ("Cycle Detection", test_cycle_detection),
        ("Auto-Liquidation", test_auto_liquidation),
        ("Illiquid Penalty", test_illiquid_penalty),
        ("Credit Score", test_credit_score),
        ("Progressive Tax", test_progressive_tax),
        ("Multi-Currency", test_multi_currency),
        ("Exchange Rate Determinism", test_exchange_rate_determinism),
        ("Scenario Branching", test_scenario_branching),
        ("DAG in Simulation", test_dag_in_simulation),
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
        print("\n*** All Phase 2 tests passed! ***")
        return True
    else:
        print(f"\n*** {total_tests - total_passed} test(s) failed ***")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
