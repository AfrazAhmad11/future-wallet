"""
Future Wallet - Main CLI Entry Point
Demonstrates usage of the deterministic financial simulation engine.
"""

import logging
import json
from decimal import Decimal
from typing import Dict, Any

from simulation_state import Asset, AssetType
from simulation_engine import (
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
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("FutureWallet")


def setup_example_simulation() -> tuple[int, SimulationInputs, int]:
    """
    Setup an example simulation scenario.
    
    Returns:
        Tuple of (seed, inputs, horizon_days)
    """
    seed = 42  # Deterministic seed
    horizon_days = 365  # One year simulation
    
    # Initial balances
    initial_balances = {
        "USD": Decimal("10000.00"),  # Starting with $10,000
        "EUR": Decimal("0.00")
    }
    
    # Initial assets
    initial_assets = [
        Asset(
            name="Emergency Fund",
            asset_type=AssetType.LIQUID,
            value=Decimal("5000.00"),
            currency="USD",
            metadata={"account_type": "savings"}
        ),
        Asset(
            name="Index Fund",
            asset_type=AssetType.YIELD_GENERATING,
            value=Decimal("20000.00"),
            currency="USD",
            metadata={"expected_annual_yield": "0.07"}
        )
    ]
    
    # Recurring income: Monthly salary
    recurring_income = [
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("5000.00"),
            frequency_days=30,  # Monthly
            start_day=0,
            description="Monthly Salary",
            currency="USD"
        )
    ]
    
    # Recurring expenses
    recurring_expenses = [
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("1500.00"),
            frequency_days=30,
            start_day=0,
            description="Rent",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("400.00"),
            frequency_days=30,
            start_day=0,
            description="Groceries",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("200.00"),
            frequency_days=30,
            start_day=0,
            description="Utilities",
            currency="USD"
        )
    ]
    
    # One-time events
    one_time_events = [
        FinancialEvent(
            day=90,
            event_type=EventType.EXPENSE,
            amount=Decimal("2000.00"),
            currency="USD",
            description="Unexpected car repair"
        ),
        FinancialEvent(
            day=180,
            event_type=EventType.INCOME,
            amount=Decimal("3000.00"),
            currency="USD",
            description="Bonus"
        )
    ]
    
    # Liabilities
    liabilities = [
        Liability(
            name="Student Loan",
            principal=Decimal("15000.00"),
            interest_rate=Decimal("0.045"),  # 4.5% annual
            payment_amount=Decimal("300.00"),
            payment_frequency_days=30,
            start_day=0,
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


def print_state_summary(engine: SimulationEngine, day: int) -> None:
    """Print a formatted summary of the current state."""
    summary = engine.get_daily_summary()
    state = engine.get_state()
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Day {day} Summary")
    logger.info(f"{'='*60}")
    logger.info(f"Net Worth: ${summary['net_worth']}")
    logger.info(f"Balances:")
    for currency, amount in summary['balances'].items():
        logger.info(f"  {currency}: ${amount}")
    logger.info(f"Assets: {summary['assets_count']}")
    logger.info(f"Recovery Slope: {summary['recovery_slope']}")
    logger.info(f"Shock Cluster Score: {summary['shock_cluster_score']}")
    logger.info(f"{'='*60}\n")


def save_results(engine: SimulationEngine, filename: str = "simulation_results.json") -> None:
    """Save simulation results to JSON file."""
    results = {
        "final_state": engine.get_state().to_dict(),
        "daily_summary": engine.get_daily_summary(),
        "total_events": len(engine.event_history),
        "snapshots_taken": len(engine.snapshots)
    }
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Results saved to {filename}")


def demonstrate_determinism(seed: int, inputs: SimulationInputs, horizon: int) -> None:
    """
    Demonstrate that the simulation is deterministic by running it twice.
    """
    logger.info("\n" + "="*60)
    logger.info("DETERMINISM TEST")
    logger.info("="*60)
    
    # Run simulation 1
    logger.info("Running simulation #1...")
    engine1 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=horizon)
    engine1.run_simulation()
    final_worth1 = engine1.get_state().get_total_net_worth()
    
    # Run simulation 2 with same seed
    logger.info("Running simulation #2 with identical parameters...")
    engine2 = SimulationEngine(seed=seed, inputs=inputs, horizon_days=horizon)
    engine2.run_simulation()
    final_worth2 = engine2.get_state().get_total_net_worth()
    
    # Compare
    logger.info(f"\nSimulation #1 Final Net Worth: ${final_worth1}")
    logger.info(f"Simulation #2 Final Net Worth: ${final_worth2}")
    logger.info(f"Results Match: {final_worth1 == final_worth2}")
    
    if final_worth1 == final_worth2:
        logger.info("✓ Determinism verified!")
    else:
        logger.error("✗ Determinism check failed!")


def demonstrate_snapshot_restore(seed: int, inputs: SimulationInputs) -> None:
    """
    Demonstrate snapshot and restore functionality.
    """
    logger.info("\n" + "="*60)
    logger.info("SNAPSHOT & RESTORE TEST")
    logger.info("="*60)
    
    horizon = 100
    snapshot_day = 50
    
    # Run with snapshots
    logger.info(f"Running simulation with snapshots every 10 days...")
    engine = SimulationEngine(seed=seed, inputs=inputs, horizon_days=horizon)
    engine.run_simulation(snapshot_frequency=10)
    
    net_worth_day_50 = engine.get_snapshot(snapshot_day)['balances']['USD']
    logger.info(f"Net worth at day {snapshot_day}: ${net_worth_day_50}")
    
    # Let it run to day 100
    final_worth = engine.get_state().get_total_net_worth()
    logger.info(f"Final net worth at day {horizon}: ${final_worth}")
    
    # Restore to day 50 and run forward again
    logger.info(f"\nRestoring to day {snapshot_day}...")
    engine.restore_to_day(snapshot_day)
    restored_worth = engine.get_state().get_balance("USD")
    logger.info(f"Restored net worth: ${restored_worth}")
    
    # Continue from day 50
    logger.info("Continuing simulation from restored state...")
    for day in range(snapshot_day, horizon + 1):
        engine.run_day(day)
        engine.state.advance_day()
    
    final_worth_after_restore = engine.get_state().get_total_net_worth()
    logger.info(f"Final net worth after restore: ${final_worth_after_restore}")
    
    # Compare
    logger.info(f"\nOriginal path final worth: ${final_worth}")
    logger.info(f"Restored path final worth: ${final_worth_after_restore}")
    logger.info(f"Paths Match: {final_worth == final_worth_after_restore}")


def run_standard_simulation() -> None:
    """Run a standard simulation with logging."""
    logger.info("="*60)
    logger.info("FUTURE WALLET - Deterministic Financial Simulation")
    logger.info("="*60)
    
    # Setup
    seed, inputs, horizon_days = setup_example_simulation()
    logger.info(f"Seed: {seed}")
    logger.info(f"Horizon: {horizon_days} days")
    logger.info(f"Initial Balance: ${inputs.initial_balances['USD']}")
    
    # Create engine
    engine = SimulationEngine(
        seed=seed,
        inputs=inputs,
        horizon_days=horizon_days
    )
    
    # Print initial state
    print_state_summary(engine, 0)
    
    # Run simulation with periodic logging
    logger.info("Starting simulation...")
    log_frequency = 30  # Log every 30 days
    snapshot_frequency = 90  # Snapshot every 90 days
    
    for day in range(horizon_days + 1):
        # Take snapshot if needed
        if day % snapshot_frequency == 0:
            engine.snapshots[day] = engine.state.take_snapshot()
        
        # Run the day
        net_change = engine.run_day(day)
        
        # Log periodically
        if day % log_frequency == 0 and day > 0:
            print_state_summary(engine, day)
        
        # Advance to next day
        engine.state.advance_day()
    
    # Final summary
    print_state_summary(engine, horizon_days)
    
    # Save results
    save_results(engine)
    
    logger.info(f"Simulation complete! Processed {len(engine.event_history)} events.")


def main() -> None:
    """Main entry point."""
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "test-determinism":
            seed, inputs, horizon = setup_example_simulation()
            demonstrate_determinism(seed, inputs, horizon)
        elif command == "test-snapshot":
            seed, inputs, _ = setup_example_simulation()
            demonstrate_snapshot_restore(seed, inputs)
        elif command == "run":
            run_standard_simulation()
        else:
            logger.error(f"Unknown command: {command}")
            logger.info("Available commands: run, test-determinism, test-snapshot")
    else:
        # Default: run standard simulation
        run_standard_simulation()


if __name__ == "__main__":
    main()
