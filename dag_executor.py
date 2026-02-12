"""
Future Wallet - DAG Executor
Implements Directed Acyclic Graph execution for daily financial operations.
Ensures strict ordering: Yield → Income → Tax → Liabilities → Liquidation → Balance
"""

from decimal import Decimal
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import logging

from simulation_state import SimulationState, Asset, AssetType
from simulation_engine import FinancialEvent, EventType


logger = logging.getLogger("DAGExecutor")


class DAGStage(Enum):
    """Stages in the DAG execution order."""
    YIELD_GENERATION = 1
    INCOME_REALIZATION = 2
    TAX_LIABILITY_CALCULATION = 3
    LIABILITY_PAYMENTS = 4
    AUTOMATED_LIQUIDATION = 5
    FINAL_BALANCE_UPDATE = 6


@dataclass
class DAGExecutionResult:
    """Results from a single day's DAG execution."""
    day: int
    yield_generated: Decimal = Decimal('0')
    income_realized: Decimal = Decimal('0')
    tax_liability: Decimal = Decimal('0')
    liability_payments: Decimal = Decimal('0')
    liquidation_amount: Decimal = Decimal('0')
    final_balance_change: Decimal = Decimal('0')
    
    # Detailed logs for each stage
    stage_logs: Dict[DAGStage, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize result to dictionary."""
        return {
            'day': self.day,
            'yield_generated': str(self.yield_generated),
            'income_realized': str(self.income_realized),
            'tax_liability': str(self.tax_liability),
            'liability_payments': str(self.liability_payments),
            'liquidation_amount': str(self.liquidation_amount),
            'final_balance_change': str(self.final_balance_change),
            'stage_logs': {stage.name: log for stage, log in self.stage_logs.items()}
        }


class DAGExecutor:
    """
    Executes daily financial operations in strict DAG order.
    
    Execution Order (strictly enforced):
    1. Yield Generation - Process returns from yield-generating assets
    2. Income Realization - Process salary, bonuses, and other income
    3. Tax Liability Calculation - Compute taxes on realized gains and income
    4. Liability Payments - Process debt payments, interest accrual
    5. Automated Liquidation - Sell assets if balance is negative (deficit)
    6. Final Balance Update - Consolidate all changes and update metrics
    """
    
    def __init__(self, state: SimulationState, tax_calculator=None):
        """
        Initialize DAG executor.
        
        Args:
            state: SimulationState instance to operate on
            tax_calculator: Optional TaxCalculator instance (will be added in Phase 4)
        """
        self.state = state
        self.tax_calculator = tax_calculator
        self.execution_history: List[DAGExecutionResult] = []
        self.current_stage: Optional[DAGStage] = None
    
    def execute_daily_cycle(
        self,
        day: int,
        events: List[FinancialEvent]
    ) -> DAGExecutionResult:
        """
        Execute one day's financial cycle following strict DAG order.
        
        Args:
            day: Current simulation day
            events: List of financial events for this day
            
        Returns:
            DAGExecutionResult with detailed breakdown of all operations
        """
        result = DAGExecutionResult(day=day)
        
        logger.info(f"Starting DAG execution for Day {day}")
        
        # Stage 1: Yield Generation
        self.current_stage = DAGStage.YIELD_GENERATION
        result.yield_generated = self._process_yield_generation(day, events)
        result.stage_logs[DAGStage.YIELD_GENERATION] = f"Generated {result.yield_generated} in yields"
        
        # Stage 2: Income Realization
        self.current_stage = DAGStage.INCOME_REALIZATION
        result.income_realized = self._process_income_realization(events)
        result.stage_logs[DAGStage.INCOME_REALIZATION] = f"Realized {result.income_realized} in income"
        
        # Stage 3: Tax Liability Calculation
        self.current_stage = DAGStage.TAX_LIABILITY_CALCULATION
        result.tax_liability = self._calculate_tax_liability(day, result.income_realized)
        result.stage_logs[DAGStage.TAX_LIABILITY_CALCULATION] = f"Tax liability: {result.tax_liability}"
        
        # Stage 4: Liability Payments
        self.current_stage = DAGStage.LIABILITY_PAYMENTS
        result.liability_payments = self._process_liability_payments(events)
        result.stage_logs[DAGStage.LIABILITY_PAYMENTS] = f"Paid {result.liability_payments} in liabilities"
        
        # Stage 5: Automated Liquidation (if needed)
        self.current_stage = DAGStage.AUTOMATED_LIQUIDATION
        current_balance = self.state.get_balance("USD")
        if current_balance < 0:
            result.liquidation_amount = self._execute_automated_liquidation()
            result.stage_logs[DAGStage.AUTOMATED_LIQUIDATION] = f"Liquidated {result.liquidation_amount} to cover deficit"
        else:
            result.stage_logs[DAGStage.AUTOMATED_LIQUIDATION] = "No liquidation needed"
        
        # Stage 6: Final Balance Update
        self.current_stage = DAGStage.FINAL_BALANCE_UPDATE
        result.final_balance_change = self._finalize_balance_update(result)
        result.stage_logs[DAGStage.FINAL_BALANCE_UPDATE] = f"Net change: {result.final_balance_change}"
        
        self.current_stage = None
        self.execution_history.append(result)
        
        logger.info(f"Completed DAG execution for Day {day}: Net change = {result.final_balance_change}")
        
        return result
    
    def _process_yield_generation(self, day: int, events: List[FinancialEvent]) -> Decimal:
        """
        Stage 1: Process yield from yield-generating assets.
        
        Args:
            day: Current day
            events: Events for this day (may include yield distribution events)
            
        Returns:
            Total yield generated
        """
        total_yield = Decimal('0')
        
        # Process yield distribution events
        for event in events:
            if event.event_type == EventType.YIELD_DISTRIBUTION:
                self.state.update_balance(event.currency, event.amount, operation="add")
                total_yield += event.amount
                logger.debug(f"Yield: +{event.amount} from {event.description}")
        
        return total_yield
    
    def _process_income_realization(self, events: List[FinancialEvent]) -> Decimal:
        """
        Stage 2: Process income events (salary, bonuses, etc.).
        
        Args:
            events: Events for this day
            
        Returns:
            Total income realized
        """
        total_income = Decimal('0')
        
        for event in events:
            if event.event_type == EventType.INCOME:
                self.state.update_balance(event.currency, event.amount, operation="add")
                total_income += event.amount
                logger.debug(f"Income: +{event.amount} from {event.description}")
        
        return total_income
    
    def _calculate_tax_liability(self, day: int, daily_income: Decimal) -> Decimal:
        """
        Stage 3: Calculate and deduct tax liability.
        
        Args:
            day: Current day
            daily_income: Income realized in Stage 2
            
        Returns:
            Total tax liability
        """
        # Placeholder for Phase 4 tax calculator integration
        # For now, apply a simple flat tax rate
        if self.tax_calculator is None:
            # Simple 20% flat tax on income
            tax_rate = Decimal('0.20')
            tax_liability = daily_income * tax_rate
        else:
            # Use sophisticated tax calculator (Phase 4)
            tax_result = self.tax_calculator.calculate_daily_tax_liability(
                daily_income=daily_income,
                realized_gains=Decimal('0'),  # TODO: Track from asset sales
                unrealized_gains=Decimal('0')  # TODO: Calculate from asset valuations
            )
            tax_liability = tax_result['total_tax']
        
        # Deduct tax from balance
        if tax_liability > 0:
            self.state.update_balance("USD", -tax_liability, operation="add")
            logger.debug(f"Tax: -{tax_liability}")
        
        return tax_liability
    
    def _process_liability_payments(self, events: List[FinancialEvent]) -> Decimal:
        """
        Stage 4: Process liability (debt) payments.
        
        Args:
            events: Events for this day
            
        Returns:
            Total liability payments made
        """
        total_payments = Decimal('0')
        
        for event in events:
            if event.event_type == EventType.LIABILITY_PAYMENT:
                self.state.update_balance(event.currency, -event.amount, operation="add")
                total_payments += event.amount
                logger.debug(f"Liability: -{event.amount} for {event.description}")
        
        return total_payments
    
    def _execute_automated_liquidation(self) -> Decimal:
        """
        Stage 5: Automatically liquidate assets to cover deficit.
        
        Liquidation priority:
        1. Liquid assets first
        2. Yield-generating assets second
        3. Illiquid assets last
        
        Returns:
            Total amount liquidated
        """
        deficit = -self.state.get_balance("USD")
        total_liquidated = Decimal('0')
        
        if deficit <= 0:
            return total_liquidated
        
        logger.warning(f"Deficit detected: {deficit}. Initiating automated liquidation.")
        
        # Sort assets by liquidation priority
        liquidation_order = [AssetType.LIQUID, AssetType.YIELD_GENERATING, AssetType.ILLIQUID]
        
        for asset_type in liquidation_order:
            if deficit <= 0:
                break
            
            # Get assets of this type
            assets_to_liquidate = [
                (name, asset) for name, asset in self.state.assets.items()
                if asset.asset_type == asset_type
            ]
            
            for asset_name, asset in assets_to_liquidate:
                if deficit <= 0:
                    break
                
                # Liquidate this asset
                liquidation_value = min(asset.value, deficit)
                
                # Remove or reduce asset
                if liquidation_value >= asset.value:
                    # Fully liquidate
                    self.state.remove_asset(asset_name)
                    logger.info(f"Fully liquidated asset '{asset_name}': +{asset.value}")
                else:
                    # Partial liquidation
                    asset.value -= liquidation_value
                    logger.info(f"Partially liquidated asset '{asset_name}': +{liquidation_value}")
                
                # Add proceeds to balance
                self.state.update_balance("USD", liquidation_value, operation="add")
                total_liquidated += liquidation_value
                deficit -= liquidation_value
        
        if deficit > 0:
            logger.error(f"Unable to fully cover deficit. Remaining deficit: {deficit}")
        
        return total_liquidated
    
    def _finalize_balance_update(self, result: DAGExecutionResult) -> Decimal:
        """
        Stage 6: Finalize balance and update metrics.
        
        Args:
            result: Execution result with all stage data
            
        Returns:
            Net balance change for the day
        """
        # Calculate net change
        net_change = (
            result.yield_generated +
            result.income_realized -
            result.tax_liability -
            result.liability_payments +
            result.liquidation_amount
        )
        
        # Update recovery and shock metrics
        self.state.update_metrics(net_change)
        
        return net_change
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of all DAG executions."""
        return {
            'total_days_executed': len(self.execution_history),
            'total_yield': str(sum(r.yield_generated for r in self.execution_history)),
            'total_income': str(sum(r.income_realized for r in self.execution_history)),
            'total_tax': str(sum(r.tax_liability for r in self.execution_history)),
            'total_liabilities': str(sum(r.liability_payments for r in self.execution_history)),
            'total_liquidations': str(sum(r.liquidation_amount for r in self.execution_history)),
            'execution_history': [r.to_dict() for r in self.execution_history]
        }
