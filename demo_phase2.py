"""
Future Wallet - Phase 2 Comprehensive Demo
Demonstrates all Phase 2 features in a realistic scenario.
"""

import logging
from decimal import Decimal
from typing import Dict, Any

from simulation_state import Asset, AssetType
from simulation_engine_v2 import (
    SimulationEngine,
    SimulationInputs,
    RecurringEvent,
    FinancialEvent,
    Liability,
    EventType
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("Phase2Demo")


def create_realistic_scenario() -> tuple[int, SimulationInputs, int]:
    """Create a realistic financial scenario for Phase 2 demo."""
    
    seed = 2026
    horizon_days = 365
    
    # Initial balances (multi-currency)
    initial_balances = {
        "USD": Decimal("5000.00"),
        "EUR": Decimal("1000.00")
    }
    
    # Initial assets (diverse portfolio)
    initial_assets = [
        Asset(
            name="Emergency_Fund",
            asset_type=AssetType.LIQUID,
            value=Decimal("3000.00"),
            currency="USD",
            metadata={"account": "savings"}
        ),
        Asset(
            name="Stock_Portfolio",
            asset_type=AssetType.YIELD_GENERATING,
            value=Decimal("15000.00"),
            currency="USD",
            metadata={"expected_yield": "0.08"}
        ),
        Asset(
            name="Real_Estate",
            asset_type=AssetType.ILLIQUID,
            value=Decimal("100000.00"),
            currency="USD",
            metadata={"property_type": "residential"}
        )
    ]
    
    # Recurring income
    recurring_income = [
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("4500.00"),
            frequency_days=30,
            description="Monthly Salary",
            currency="USD",
            taxable=True
        ),
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("300.00"),
            frequency_days=90,
            description="Dividend Income",
            currency="USD",
            taxable=True
        )
    ]
    
    # Recurring expenses
    recurring_expenses = [
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("1200.00"),
            frequency_days=30,
            description="Rent",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("500.00"),
            frequency_days=30,
            description="Groceries",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("300.00"),
            frequency_days=30,
            description="Utilities",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("200.00"),
            frequency_days=30,
            description="Transportation",
            currency="USD"
        )
    ]
    
    # One-time events (including financial shocks)
    one_time_events = [
        FinancialEvent(
            day=45,
            event_type=EventType.EXPENSE,
            amount=Decimal("3000.00"),
            currency="USD",
            description="Medical Emergency",
            taxable=False
        ),
        FinancialEvent(
            day=120,
            event_type=EventType.INCOME,
            amount=Decimal("2000.00"),
            currency="USD",
            description="Tax Refund",
            taxable=False
        ),
        FinancialEvent(
            day=200,
            event_type=EventType.EXPENSE,
            amount=Decimal("5000.00"),
            currency="USD",
            description="Car Purchase Down Payment",
            taxable=False
        ),
        FinancialEvent(
            day=300,
            event_type=EventType.INCOME,
            amount=Decimal("5000.00"),
            currency="USD",
            description="Year-End Bonus",
            taxable=True
        )
    ]
    
    # Liabilities (triggers credit score tracking)
    liabilities = [
        Liability(
            name="Student_Loan",
            principal=Decimal("20000.00"),
            interest_rate=Decimal("0.045"),
            payment_amount=Decimal("400.00"),
            payment_frequency_days=30,
            currency="USD"
        ),
        Liability(
            name="Credit_Card",
            principal=Decimal("2000.00"),
            interest_rate=Decimal("0.189"),
            payment_amount=Decimal("100.00"),
            payment_frequency_days=30,
            currency="USD"
        )
    ]
    
    inputs = SimulationInputs(
        initial_balances=initial_balances,
        initial_assets=initial_assets,
        recurring_income=recurring_income,
        recurring_expenses=recurring_expenses,
        one_time_events=one_time_events,
        liabilities=liabilities
    )
    
    return seed, inputs, horizon_days


def print_detailed_summary(engine: SimulationEngine, day: int) -> None:
    """Print detailed summary with Phase 2 metrics."""
    summary = engine.get_daily_summary()
    state = engine.get_state()
    
    logger.info(f"\n{'='*70}")
    logger.info(f"Day {day} - Detailed Financial Summary")
    logger.info(f"{'='*70}")
    
    # Balances
    logger.info("Balances:")
    for currency, amount in state.balances.items():
        logger.info(f"  {currency}: ${amount}")
    
    # Net worth
    logger.info(f"\nNet Worth: ${summary['net_worth']}")
    
    # Assets
    logger.info(f"\nAssets ({summary['assets_count']}):")
    for name, asset in state.assets.items():
        logger.info(f"  {name}: ${asset.value} ({asset.asset_type.value})")
    
    # Credit score
    logger.info(f"\nCredit Score: {summary['credit_score']} ({summary['credit_risk']})")
    logger.info(f"  On-time payments: {state.credit_score.on_time_payments}")
    logger.info(f"  Missed payments: {state.credit_score.missed_payments}")
    
    # Taxes
    logger.info(f"\nTaxes Paid YTD: ${summary['taxes_paid']}")
    logger.info(f"Taxable Income YTD: ${state.taxable_income_ytd}")
    
    # Liquidations
    if state.liquidation_history:
        logger.info(f"\nAuto-Liquidations: {summary['liquidations']}")
        recent = state.liquidation_history[-3:]  # Last 3
        for liq in recent:
            logger.info(f"  Day {liq['day']}: {liq['asset']} - ${liq['amount']}")
    
    # Metrics
    logger.info(f"\nRecovery Slope: {summary['recovery_slope']}")
    logger.info(f"Shock Cluster Score: {summary['shock_cluster_score']}")
    
    # Exchange rates (sample)
    logger.info(f"\nExchange Rates:")
    usd_eur = state.exchange_rate_manager.get_rate("USD", "EUR")
    logger.info(f"  USD/EUR: {usd_eur}")
    
    logger.info(f"{'='*70}\n")


def demonstrate_scenario_branching(base_engine: SimulationEngine) -> None:
    """Demonstrate parallel scenario branching."""
    logger.info("\n" + "="*70)
    logger.info("SCENARIO BRANCHING DEMONSTRATION")
    logger.info("="*70)
    
    base_worth = base_engine.get_state().get_total_net_worth()
    logger.info(f"Base scenario final net worth: ${base_worth}")
    
    # Scenario 1: Conservative (extra savings)
    def conservative_modification(state):
        state.update_balance("USD", Decimal("10000.00"), "add")
        logger.info("  Applied: Added $10,000 emergency savings")
    
    conservative = base_engine.branch_scenario(
        from_day=180,
        scenario_name="conservative",
        modifications=conservative_modification
    )
    
    # Run conservative scenario
    for day in range(180, 366):
        conservative.run_day(day)
        conservative.state.advance_day()
    
    conservative_worth = conservative.get_state().get_total_net_worth()
    logger.info(f"Conservative scenario final net worth: ${conservative_worth}")
    logger.info(f"  Difference: ${conservative_worth - base_worth}")
    
    # Scenario 2: Aggressive (liquidate illiquid assets, invest in yield)
    def aggressive_modification(state):
        # Sell real estate
        if "Real_Estate" in state.assets:
            re_value = state.assets["Real_Estate"].value
            state.remove_asset("Real_Estate")
            # 10% penalty on illiquid
            proceeds = re_value * Decimal("0.90")
            state.update_balance("USD", proceeds, "add")
            logger.info(f"  Applied: Liquidated Real Estate for ${proceeds}")
            
            # Invest in yield-generating
            state.add_asset(Asset(
                name="Aggressive_Portfolio",
                asset_type=AssetType.YIELD_GENERATING,
                value=proceeds,
                currency="USD"
            ))
            logger.info(f"  Applied: Invested in high-yield portfolio")
    
    aggressive = base_engine.branch_scenario(
        from_day=180,
        scenario_name="aggressive",
        modifications=aggressive_modification
    )
    
    # Run aggressive scenario
    for day in range(180, 366):
        aggressive.run_day(day)
        aggressive.state.advance_day()
    
    aggressive_worth = aggressive.get_state().get_total_net_worth()
    logger.info(f"Aggressive scenario final net worth: ${aggressive_worth}")
    logger.info(f"  Difference: ${aggressive_worth - base_worth}")
    
    # Comparison
    logger.info("\nScenario Comparison:")
    logger.info(f"  Base:         ${base_worth}")
    logger.info(f"  Conservative: ${conservative_worth} ({((conservative_worth/base_worth - 1)*100):.2f}%)")
    logger.info(f"  Aggressive:   ${aggressive_worth} ({((aggressive_worth/base_worth - 1)*100):.2f}%)")


def run_comprehensive_demo() -> None:
    """Run comprehensive Phase 2 demonstration."""
    logger.info("="*70)
    logger.info("FUTURE WALLET - PHASE 2 COMPREHENSIVE DEMO")
    logger.info("="*70)
    
    # Setup scenario
    seed, inputs, horizon_days = create_realistic_scenario()
    logger.info(f"Seed: {seed}")
    logger.info(f"Horizon: {horizon_days} days")
    logger.info(f"Features: DAG, Auto-Liquidation, Credit, Tax, Multi-Currency, Branching")
    
    # Create engine
    engine = SimulationEngine(
        seed=seed,
        inputs=inputs,
        horizon_days=horizon_days,
        base_currency="USD"
    )
    
    # Initial state
    print_detailed_summary(engine, 0)
    
    # Run simulation with periodic reporting
    logger.info("Starting simulation...")
    log_days = [30, 60, 90, 120, 180, 240, 300, 365]
    snapshot_frequency = 90
    
    for day in range(horizon_days + 1):
        # Take snapshot
        if day % snapshot_frequency == 0:
            engine.snapshots[day] = engine.state.take_snapshot()
        
        # Run day (with DAG visualization on key days)
        visualize = day in [30, 45, 200]  # Days with interesting events
        engine.run_day(day, visualize_dag=visualize)
        
        # Log summary
        if day in log_days:
            print_detailed_summary(engine, day)
            
            # Show DAG visualization if available
            if day in engine.dag_visualizations:
                logger.info(f"DAG Execution Order for Day {day}:")
                logger.info(engine.dag_visualizations[day])
        
        # Advance
        engine.state.advance_day()
    
    # Final summary
    logger.info("\n" + "="*70)
    logger.info("SIMULATION COMPLETE")
    logger.info("="*70)
    
    final_summary = engine.get_daily_summary()
    state = engine.get_state()
    
    logger.info(f"Total Events Processed: {len(engine.event_history)}")
    logger.info(f"Snapshots Taken: {len(engine.snapshots)}")
    logger.info(f"Auto-Liquidations: {len(state.liquidation_history)}")
    logger.info(f"Final Net Worth: ${final_summary['net_worth']}")
    logger.info(f"Final Credit Score: {final_summary['credit_score']} ({final_summary['credit_risk']})")
    
    # Demonstrate scenario branching
    demonstrate_scenario_branching(engine)
    
    logger.info("\n" + "="*70)
    logger.info("Phase 2 Demo Complete!")
    logger.info("="*70)


if __name__ == "__main__":
    run_comprehensive_demo()
