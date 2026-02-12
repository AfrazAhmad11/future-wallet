"""
Future Wallet - Phase 2 Demonstration
Showcases all Phase 2 Core Functional Layers:
1. DAG Architecture with 6-stage execution
2. Credit Score Formula with debt ratio, punctuality, and restructuring
3. Taxation Logic with realized vs unrealized gains
4. Vibe & Pet State with 30/40/30 weighted formula
"""

import logging
import json
from decimal import Decimal
from typing import Dict, Any

from simulation_state import SimulationState, Asset, AssetType
from simulation_engine import (
    SimulationEngine,
    SimulationInputs,
    RecurringEvent,
    FinancialEvent,
    Liability,
    EventType
)
from dag_executor import DAGExecutor
from tax_calculator import TaxCalculator
from credit_score_module import CreditScoreMetrics, calculate_debt_ratio
from vibe_calculator import VibeCalculator, PetState


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("Phase2Demo")


def setup_phase2_simulation() -> tuple[int, SimulationInputs, int]:
    """
    Setup a Phase 2 simulation scenario with all components.
    
    Returns:
        Tuple of (seed, inputs, horizon_days)
    """
    seed = 42  # Deterministic seed
    horizon_days = 180  # 6 months simulation
    
    # Initial balances
    initial_balances = {
        "USD": Decimal("15000.00"),  # Starting with $15,000
    }
    
    # Initial assets
    initial_assets = [
        Asset(
            name="Emergency Fund",
            asset_type=AssetType.LIQUID,
            value=Decimal("10000.00"),
            currency="USD",
            metadata={"account_type": "savings"}
        ),
        Asset(
            name="Index Fund",
            asset_type=AssetType.YIELD_GENERATING,
            value=Decimal("50000.00"),
            currency="USD",
            metadata={"expected_annual_yield": "0.07"}
        ),
        Asset(
            name="Real Estate",
            asset_type=AssetType.ILLIQUID,
            value=Decimal("200000.00"),
            currency="USD",
            metadata={"property_type": "residential"}
        )
    ]
    
    # Recurring income: Monthly salary
    recurring_income = [
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal("6000.00"),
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
            amount=Decimal("2000.00"),
            frequency_days=30,
            start_day=0,
            description="Rent",
            currency="USD"
        ),
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal("600.00"),
            frequency_days=30,
            start_day=0,
            description="Groceries & Utilities",
            currency="USD"
        ),
    ]
    
    # One-time events
    one_time_events = [
        FinancialEvent(
            day=60,
            event_type=EventType.EXPENSE,
            amount=Decimal("3000.00"),
            currency="USD",
            description="Unexpected medical expense"
        ),
        FinancialEvent(
            day=120,
            event_type=EventType.INCOME,
            amount=Decimal("5000.00"),
            currency="USD",
            description="Year-end bonus"
        ),
    ]
    
    # Liabilities
    liabilities = [
        Liability(
            name="Student Loan",
            principal=Decimal("25000.00"),
            interest_rate=Decimal("0.045"),  # 4.5% annual
            payment_amount=Decimal("400.00"),
            payment_frequency_days=30,
            start_day=0,
            currency="USD"
        ),
        Liability(
            name="Car Loan",
            principal=Decimal("15000.00"),
            interest_rate=Decimal("0.055"),  # 5.5% annual
            payment_amount=Decimal("350.00"),
            payment_frequency_days=30,
            start_day=0,
            currency="USD"
        )
    ]
    
    # Add yield distribution events for index fund
    # 7% annual = ~0.019% daily
    daily_yield_rate = Decimal("0.00019")
    for day in range(0, horizon_days + 1):
        yield_amount = Decimal("50000.00") * daily_yield_rate
        one_time_events.append(
            FinancialEvent(
                day=day,
                event_type=EventType.YIELD_DISTRIBUTION,
                amount=yield_amount,
                currency="USD",
                description="Index Fund Daily Yield"
            )
        )
    
    inputs = SimulationInputs(
        initial_balances=initial_balances,
        initial_assets=initial_assets,
        recurring_income=recurring_income,
        recurring_expenses=recurring_expenses,
        one_time_events=one_time_events,
        liabilities=liabilities
    )
    
    return seed, inputs, horizon_days


def run_phase2_simulation() -> None:
    """Run a complete Phase 2 simulation with all components."""
    logger.info("="*80)
    logger.info("FUTURE WALLET - PHASE 2 DEMONSTRATION")
    logger.info("="*80)
    
    # Setup
    seed, inputs, horizon_days = setup_phase2_simulation()
    logger.info(f"Seed: {seed}")
    logger.info(f"Horizon: {horizon_days} days")
    logger.info(f"Initial Balance: ${inputs.initial_balances['USD']}")
    logger.info(f"Initial Assets: {len(inputs.initial_assets)}")
    
    # Initialize Phase 2 components
    state = SimulationState(
        seed=seed,
        initial_balances=inputs.initial_balances,
        initial_assets=inputs.initial_assets,
        start_day=0
    )
    
    tax_calculator = TaxCalculator()
    dag_executor = DAGExecutor(state, tax_calculator)
    credit_score = CreditScoreMetrics()
    vibe_calculator = VibeCalculator()
    
    # Create engine for event generation
    engine = SimulationEngine(
        seed=seed,
        inputs=inputs,
        horizon_days=horizon_days
    )
    
    logger.info("\nStarting Phase 2 simulation with DAG execution...")
    logger.info("-" * 80)
    
    # Run simulation day by day
    for day in range(horizon_days + 1):
        # Get events for this day
        events = engine._get_events_for_day(day)
        
        # Execute DAG cycle
        result = dag_executor.execute_daily_cycle(day, events)
        
        # Update credit score (after liability payments)
        total_liabilities = sum(
            lib.principal for lib in inputs.liabilities
        )
        total_assets = state.get_total_net_worth()
        debt_ratio = calculate_debt_ratio(total_liabilities, total_assets)
        
        # Determine payment success (simplified: success if balance > 0 after payments)
        payment_success = state.get_balance("USD") >= 0
        
        new_credit_score = credit_score.calculate_next_score(
            debt_ratio=debt_ratio,
            payment_success=payment_success,
            restructuring_delta=0
        )
        
        # Update vibe score and pet state
        vibe_score = vibe_calculator.calculate_vibe_score(state)
        pet_state = vibe_calculator.get_pet_state(vibe_score)
        
        # Log every 30 days
        if day % 30 == 0:
            logger.info(f"\n📅 Day {day} Summary:")
            logger.info(f"  Balance: ${state.get_balance('USD'):.2f}")
            logger.info(f"  Net Worth: ${state.get_total_net_worth():.2f}")
            logger.info(f"  Yield: ${result.yield_generated:.2f}")
            logger.info(f"  Income: ${result.income_realized:.2f}")
            logger.info(f"  Tax: ${result.tax_liability:.2f}")
            logger.info(f"  Liabilities: ${result.liability_payments:.2f}")
            logger.info(f"  Liquidation: ${result.liquidation_amount:.2f}")
            logger.info(f"  Net Change: ${result.final_balance_change:.2f}")
            logger.info(f"  Credit Score: {new_credit_score} ({credit_score.get_score_rating()})")
            logger.info(f"  Vibe Score: {vibe_score:.1f}/100")
            logger.info(f"  Pet State: {pet_state.value.upper()} - {vibe_calculator.get_pet_message(pet_state)}")
        
        # Advance day
        state.advance_day()
    
    # Final summary
    logger.info("\n" + "="*80)
    logger.info("FINAL RESULTS")
    logger.info("="*80)
    
    final_balance = state.get_balance("USD")
    final_net_worth = state.get_total_net_worth()
    final_credit_score = credit_score.current_score
    final_vibe_score = vibe_calculator.vibe_history[-1] if vibe_calculator.vibe_history else Decimal("0")
    final_pet_state = vibe_calculator.pet_state_history[-1] if vibe_calculator.pet_state_history else PetState.CONTENT
    
    logger.info(f"\n💰 Financial Status:")
    logger.info(f"  Final Balance: ${final_balance:.2f}")
    logger.info(f"  Final Net Worth: ${final_net_worth:.2f}")
    logger.info(f"  Total Assets: {len(state.assets)}")
    
    logger.info(f"\n📊 Tax Summary:")
    tax_summary = tax_calculator.get_annual_summary()
    logger.info(f"  Total Income: ${tax_summary['annual_income']:.2f}")
    logger.info(f"  Realized Gains: ${tax_summary['annual_realized_gains']:.2f}")
    logger.info(f"  Unrealized Gains: ${tax_summary['annual_unrealized_gains']:.2f}")
    logger.info(f"  Total Tax Paid: ${tax_summary['total_tax_paid']:.2f}")
    logger.info(f"  Effective Tax Rate: {tax_summary['effective_tax_rate']:.2%}")
    
    logger.info(f"\n💳 Credit Score:")
    credit_breakdown = credit_score.get_component_breakdown()
    logger.info(f"  Final Score: {final_credit_score} ({credit_breakdown['rating']})")
    logger.info(f"  Debt Ratio: {credit_breakdown['latest_debt_ratio']}")
    logger.info(f"  Punctuality Rate: {credit_breakdown['punctuality_rate']}")
    logger.info(f"  Trend: {credit_breakdown['score_trend']}")
    
    logger.info(f"\n✨ Vibe & Pet State:")
    vibe_breakdown = vibe_calculator.get_component_breakdown(state)
    logger.info(f"  Final Vibe Score: {final_vibe_score:.1f}/100")
    logger.info(f"  Pet State: {final_pet_state.value.upper()}")
    logger.info(f"  Shock Score: {vibe_breakdown['shock_score']:.1f}/100")
    logger.info(f"  Liquidity Score: {vibe_breakdown['liquidity_score']:.1f}/100")
    logger.info(f"  Recovery Score: {vibe_breakdown['recovery_score']:.1f}/100")
    logger.info(f"  {vibe_calculator.get_pet_message(final_pet_state)}")
    
    logger.info(f"\n📈 Metrics:")
    logger.info(f"  Recovery Slope: {state.recovery_metrics.get_slope():.4f}")
    logger.info(f"  Shock Cluster Score: {state.shock_clustering.get_cluster_score():.4f}")
    
    # Save results
    results = {
        "simulation_config": {
            "seed": seed,
            "horizon_days": horizon_days,
            "initial_balance": str(inputs.initial_balances["USD"]),
            "initial_assets_count": len(inputs.initial_assets)
        },
        "final_state": {
            "balance": str(final_balance),
            "net_worth": str(final_net_worth),
            "assets_count": len(state.assets)
        },
        "tax_summary": {k: str(v) for k, v in tax_summary.items()},
        "credit_score": {
            "final_score": str(final_credit_score),
            "rating": credit_breakdown['rating'],
            "trend": credit_breakdown['score_trend']
        },
        "vibe_state": {
            "final_vibe_score": str(final_vibe_score),
            "pet_state": final_pet_state.value,
            "component_scores": {k: str(v) for k, v in vibe_breakdown.items()}
        },
        "dag_summary": dag_executor.get_execution_summary()
    }
    
    output_file = "phase2_results.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"\n✅ Results saved to {output_file}")
    logger.info("\n" + "="*80)
    logger.info("PHASE 2 DEMONSTRATION COMPLETE")
    logger.info("="*80)


def main() -> None:
    """Main entry point."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "help":
        print("Future Wallet - Phase 2 Demonstration")
        print("\nUsage: python main_phase2.py")
        print("\nThis demonstrates all Phase 2 Core Functional Layers:")
        print("  1. DAG Architecture (6-stage execution)")
        print("  2. Credit Score Formula (debt ratio, punctuality, restructuring)")
        print("  3. Taxation Logic (realized vs unrealized gains)")
        print("  4. Vibe & Pet State (30/40/30 weighted formula)")
        return
    
    run_phase2_simulation()


if __name__ == "__main__":
    main()
