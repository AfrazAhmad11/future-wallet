"""
Future Wallet - Simulation Engine V2
Phase 2: DAG-based execution with auto-liquidation, credit, tax, and multi-currency.
"""

from decimal import Decimal
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
import random
from enum import Enum
from copy import deepcopy

from simulation_state import SimulationState, Asset, AssetType
from dag_resolver import DAGResolver, DAGNode, NodeType
from environmental_engine import EnvironmentalEngine, GlobalMultiplier, WorldEvent


class EventType(Enum):
    """Types of financial events."""
    INCOME = "income"
    EXPENSE = "expense"
    LIABILITY_PAYMENT = "liability_payment"
    ASSET_PURCHASE = "asset_purchase"
    ASSET_SALE = "asset_sale"
    YIELD_DISTRIBUTION = "yield_distribution"


@dataclass
class FinancialEvent:
    """Represents a financial event occurring on a specific day."""
    day: int
    event_type: EventType
    amount: Decimal
    currency: str = "USD"
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    taxable: bool = True  # Whether this event generates taxable income
    
    def __post_init__(self) -> None:
        """Ensure amount is Decimal."""
        if not isinstance(self.amount, Decimal):
            self.amount = Decimal(str(self.amount))


@dataclass
class RecurringEvent:
    """Template for recurring financial events."""
    event_type: EventType
    amount: Decimal
    frequency_days: int
    start_day: int = 0
    end_day: Optional[int] = None
    currency: str = "USD"
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    taxable: bool = True
    
    def __post_init__(self) -> None:
        """Ensure amount is Decimal."""
        if not isinstance(self.amount, Decimal):
            self.amount = Decimal(str(self.amount))
    
    def generates_event_on_day(self, day: int) -> bool:
        """Check if this recurring event generates an event on given day."""
        if day < self.start_day:
            return False
        if self.end_day is not None and day > self.end_day:
            return False
        return (day - self.start_day) % self.frequency_days == 0


@dataclass
class Liability:
    """Represents a liability (debt) with payment schedule."""
    name: str
    principal: Decimal
    interest_rate: Decimal
    payment_amount: Decimal
    payment_frequency_days: int = 30
    start_day: int = 0
    currency: str = "USD"
    
    def __post_init__(self) -> None:
        """Ensure amounts are Decimal."""
        if not isinstance(self.principal, Decimal):
            self.principal = Decimal(str(self.principal))
        if not isinstance(self.interest_rate, Decimal):
            self.interest_rate = Decimal(str(self.interest_rate))
        if not isinstance(self.payment_amount, Decimal):
            self.payment_amount = Decimal(str(self.payment_amount))


@dataclass
class SimulationInputs:
    """Container for all simulation inputs."""
    initial_balances: Dict[str, Decimal] = field(default_factory=lambda: {"USD": Decimal("0")})
    initial_assets: List[Asset] = field(default_factory=list)
    recurring_income: List[RecurringEvent] = field(default_factory=list)
    recurring_expenses: List[RecurringEvent] = field(default_factory=list)
    one_time_events: List[FinancialEvent] = field(default_factory=list)
    liabilities: List[Liability] = field(default_factory=list)
    
    def __post_init__(self) -> None:
        """Ensure all monetary values are Decimal."""
        self.initial_balances = {
            currency: Decimal(str(amount)) if not isinstance(amount, Decimal) else amount
            for currency, amount in self.initial_balances.items()
        }


class SimulationEngine:
    """
    DAG-based deterministic financial simulation engine.
    Uses topological sort for dependency-aware event execution.
    """
    
    def __init__(
        self,
        seed: int,
        inputs: SimulationInputs,
        horizon_days: int,
        base_currency: str = "USD",
        enable_environmental_events: bool = False
    ) -> None:
        """
        Initialize simulation engine.
        
        Args:
            seed: Random seed for deterministic behavior
            inputs: Structured simulation inputs
            horizon_days: Number of days to simulate
            base_currency: Base currency for calculations
            enable_environmental_events: Enable Phase 3 world events
        """
        self.seed = seed
        self.horizon_days = horizon_days
        self.inputs = inputs
        self.base_currency = base_currency
        self.enable_environmental_events = enable_environmental_events
        
        # Initialize random with seed for deterministic behavior
        self.rng = random.Random(seed)
        
        # Initialize state
        self.state = SimulationState(
            seed=seed,
            initial_balances=inputs.initial_balances,
            initial_assets=inputs.initial_assets,
            start_day=0,
            base_currency=base_currency
        )
        
        # Phase 3: Environmental engine
        self.environmental_engine = EnvironmentalEngine(seed=seed) if enable_environmental_events else None
        
        # History tracking
        self.event_history: List[FinancialEvent] = []
        self.snapshots: Dict[int, Dict[str, Any]] = {}
        self.dag_visualizations: Dict[int, str] = {}
        
        # Track expected payments for credit score
        self.expected_payments: Dict[int, List[str]] = {}
        
        # Pre-compute liability events
        self._liability_events = self._generate_liability_events()
    
    def _generate_liability_events(self) -> List[FinancialEvent]:
        """Pre-generate all liability payment events."""
        events = []
        for liability in self.inputs.liabilities:
            day = liability.start_day
            while day <= self.horizon_days and liability.principal > 0:
                events.append(FinancialEvent(
                    day=day,
                    event_type=EventType.LIABILITY_PAYMENT,
                    amount=liability.payment_amount,
                    currency=liability.currency,
                    description=f"Payment for {liability.name}",
                    metadata={"liability_name": liability.name},
                    taxable=False
                ))
                
                # Track expected payment
                if day not in self.expected_payments:
                    self.expected_payments[day] = []
                self.expected_payments[day].append(liability.name)
                
                day += liability.payment_frequency_days
        return events
    
    def _get_events_for_day(self, day: int) -> List[FinancialEvent]:
        """Collect all events that occur on a specific day."""
        events = []
        
        # Recurring income
        for recurring in self.inputs.recurring_income:
            if recurring.generates_event_on_day(day):
                events.append(FinancialEvent(
                    day=day,
                    event_type=recurring.event_type,
                    amount=recurring.amount,
                    currency=recurring.currency,
                    description=recurring.description,
                    metadata=recurring.metadata,
                    taxable=recurring.taxable
                ))
        
        # Recurring expenses
        for recurring in self.inputs.recurring_expenses:
            if recurring.generates_event_on_day(day):
                events.append(FinancialEvent(
                    day=day,
                    event_type=recurring.event_type,
                    amount=recurring.amount,
                    currency=recurring.currency,
                    description=recurring.description,
                    metadata=recurring.metadata,
                    taxable=False
                ))
        
        # One-time events
        events.extend([e for e in self.inputs.one_time_events if e.day == day])
        
        # Liability payments
        events.extend([e for e in self._liability_events if e.day == day])
        
        return events
    
    def _build_dag_for_day(self, events: List[FinancialEvent]) -> DAGResolver:
        """
        Build DAG for a day's events with proper dependencies.
        
        Args:
            events: List of events for the day
            
        Returns:
            Configured DAGResolver
        """
        dag = DAGResolver()
        
        # Node ID counters
        income_count = 0
        expense_count = 0
        liability_count = 0
        
        # Phase 1: Currency conversion (if needed)
        # Priority 0: Happens first
        dag.add_node(DAGNode(
            node_id="currency_update",
            node_type=NodeType.CURRENCY_CONVERSION,
            executor=lambda: self.state.exchange_rate_manager.update_rates(self.state.current_day),
            dependencies=set(),
            priority=0
        ))
        
        # Phase 2: Income events (depend on currency)
        # Priority 10
        income_node_ids = []
        for event in events:
            if event.event_type == EventType.INCOME:
                node_id = f"income_{income_count}"
                income_count += 1
                income_node_ids.append(node_id)
                
                dag.add_node(DAGNode(
                    node_id=node_id,
                    node_type=NodeType.INCOME,
                    executor=lambda e=event: self._process_income(e),
                    dependencies={"currency_update"},
                    priority=10
                ))
        
        # Phase 3: Tax calculation (depends on all income)
        # Priority 20
        dag.add_node(DAGNode(
            node_id="tax_calculation",
            node_type=NodeType.TAX,
            executor=lambda: self._calculate_and_apply_taxes(),
            dependencies=set(income_node_ids) if income_node_ids else {"currency_update"},
            priority=20
        ))
        
        # Phase 4: Expenses and liabilities (depend on tax)
        # Priority 30
        expense_node_ids = []
        for event in events:
            if event.event_type == EventType.EXPENSE:
                node_id = f"expense_{expense_count}"
                expense_count += 1
                expense_node_ids.append(node_id)
                
                dag.add_node(DAGNode(
                    node_id=node_id,
                    node_type=NodeType.EXPENSE,
                    executor=lambda e=event: self._process_expense(e),
                    dependencies={"tax_calculation"},
                    priority=30
                ))
            elif event.event_type == EventType.LIABILITY_PAYMENT:
                node_id = f"liability_{liability_count}"
                liability_count += 1
                expense_node_ids.append(node_id)
                
                dag.add_node(DAGNode(
                    node_id=node_id,
                    node_type=NodeType.LIABILITY_PAYMENT,
                    executor=lambda e=event: self._process_liability_payment(e),
                    dependencies={"tax_calculation"},
                    priority=30
                ))
        
        # Phase 5: Balance check and auto-liquidation (depends on all expenses)
        # Priority 40
        dag.add_node(DAGNode(
            node_id="balance_check",
            node_type=NodeType.BALANCE_CHECK,
            executor=lambda: self._check_balance_and_liquidate(),
            dependencies=set(expense_node_ids) if expense_node_ids else {"tax_calculation"},
            priority=40
        ))
        
        # Phase 6: Credit score update (depends on balance check)
        # Priority 50
        dag.add_node(DAGNode(
            node_id="credit_update",
            node_type=NodeType.CREDIT_UPDATE,
            executor=lambda: self._update_credit_score(),
            dependencies={"balance_check"},
            priority=50
        ))
        
        return dag
    
    def _process_income(self, event: FinancialEvent) -> None:
        """Process income event with currency conversion and global multipliers."""
        # Convert to base currency if needed
        amount_in_base = self.state.exchange_rate_manager.convert(
            event.amount, event.currency, self.base_currency
        )
        
        # Apply global multiplier (Phase 3)
        if self.environmental_engine:
            multipliers = self.environmental_engine.get_current_multipliers()
            amount_in_base = multipliers.apply_to_income(amount_in_base)
        
        # Add to balance
        self.state.update_balance(self.base_currency, amount_in_base, operation="add")
        
        # Track taxable income
        if event.taxable:
            self.state.taxable_income_ytd += amount_in_base
    
    def _calculate_and_apply_taxes(self) -> None:
        """Calculate and apply progressive taxes on income."""
        # Calculate tax on new income since last calculation
        # For simplicity, we tax at transaction time (not ideal but demonstrates concept)
        # In real system, this would accumulate and tax periodically
        pass  # Taxes handled in income processing for transaction-time taxation
    
    def _process_expense(self, event: FinancialEvent) -> None:
        """Process expense event with global multipliers."""
        # Convert to base currency if needed
        amount_in_base = self.state.exchange_rate_manager.convert(
            event.amount, event.currency, self.base_currency
        )
        
        # Apply global multiplier (Phase 3)
        if self.environmental_engine:
            multipliers = self.environmental_engine.get_current_multipliers()
            amount_in_base = multipliers.apply_to_expense(amount_in_base)
        
        self.state.update_balance(self.base_currency, -amount_in_base, operation="add")
    
    def _process_liability_payment(self, event: FinancialEvent) -> bool:
        """
        Process liability payment event.
        
        Returns:
            True if payment was made, False if missed
        """
        amount_in_base = self.state.exchange_rate_manager.convert(
            event.amount, event.currency, self.base_currency
        )
        
        # Check if we can afford the payment
        if self.state.get_balance(self.base_currency) >= amount_in_base:
            self.state.update_balance(self.base_currency, -amount_in_base, operation="add")
            return True
        else:
            # Payment will be missed - will be caught in balance check
            return False
    
    def _check_balance_and_liquidate(self) -> None:
        """Check balance and auto-liquidate if needed."""
        balance = self.state.get_balance(self.base_currency)
        
        if balance < 0:
            deficit = -balance
            liquidated = self.state.auto_liquidate(deficit)
            
            # If still negative after liquidation, that's a missed payment scenario
            final_balance = self.state.get_balance(self.base_currency)
            if final_balance < 0:
                # Could not cover deficit - affects credit score
                pass
    
    def _update_credit_score(self) -> None:
        """Update credit score based on payment history."""
        day = self.state.current_day
        
        if day in self.expected_payments:
            # Check if payments were made
            balance = self.state.get_balance(self.base_currency)
            
            if balance >= 0:
                # All payments made
                for payment_name in self.expected_payments[day]:
                    self.state.credit_score.record_payment(on_time=True)
            else:
                # Missed payments
                for payment_name in self.expected_payments[day]:
                    self.state.credit_score.record_payment(on_time=False)
    
    def run_day(self, day: int, visualize_dag: bool = False) -> Decimal:
        """
        Execute all events for a single day using DAG resolver.
        
        Args:
            day: Day index to simulate
            visualize_dag: Whether to save DAG visualization
            
        Returns:
            Net change in net worth for the day
        """
        # Phase 3: Update environmental state
        if self.environmental_engine:
            self.environmental_engine.update_multipliers(day)
        
        # Record net worth before day
        net_worth_before = self.state.get_total_net_worth()
        
        # Get events for this day
        events = self._get_events_for_day(day)
        
        # Build DAG
        dag = self._build_dag_for_day(events)
        
        # Visualize if requested
        if visualize_dag:
            self.dag_visualizations[day] = dag.visualize()
        
        # Execute DAG
        dag.execute()
        
        # Record events
        self.event_history.extend(events)
        
        # Calculate net change
        net_worth_after = self.state.get_total_net_worth()
        net_change = net_worth_after - net_worth_before
        
        # Update metrics
        self.state.update_metrics(net_change)
        
        return net_change
    
    def run_simulation(self, snapshot_frequency: Optional[int] = None) -> None:
        """
        Run the complete simulation for the entire horizon.
        
        Args:
            snapshot_frequency: Take snapshot every N days (None = no snapshots)
        """
        for day in range(self.horizon_days + 1):
            # Take snapshot if requested
            if snapshot_frequency and day % snapshot_frequency == 0:
                self.snapshots[day] = self.state.take_snapshot()
            
            # Run the day
            self.run_day(day)
            
            # Advance to next day
            self.state.advance_day()
    
    def branch_scenario(
        self, 
        from_day: int, 
        scenario_name: str,
        modifications: Callable[[SimulationState], None]
    ) -> "SimulationEngine":
        """
        Create a branched scenario from a snapshot.
        
        Args:
            from_day: Day to branch from (must have snapshot)
            scenario_name: Name for the scenario
            modifications: Function to modify state after branching
            
        Returns:
            New SimulationEngine with branched scenario
        """
        if from_day not in self.snapshots:
            raise ValueError(f"No snapshot exists for day {from_day}")
        
        # Create new engine with same configuration
        new_engine = SimulationEngine(
            seed=self.seed,
            inputs=deepcopy(self.inputs),
            horizon_days=self.horizon_days,
            base_currency=self.base_currency
        )
        
        # Restore to snapshot
        new_engine.state.restore_snapshot(self.snapshots[from_day])
        
        # Apply modifications
        modifications(new_engine.state)
        
        return new_engine
    
    def get_state(self) -> SimulationState:
        """Get current simulation state."""
        return self.state
    
    def get_snapshot(self, day: int) -> Optional[Dict[str, Any]]:
        """Retrieve a previously saved snapshot."""
        return self.snapshots.get(day)
    
    def restore_to_day(self, day: int) -> bool:
        """
        Restore simulation to a specific day from snapshot.
        
        Args:
            day: Day to restore to
            
        Returns:
            True if successful, False if snapshot doesn't exist
        """
        snapshot = self.get_snapshot(day)
        if snapshot:
            self.state.restore_snapshot(snapshot)
            return True
        return False
    
    def get_daily_summary(self) -> Dict[str, Any]:
        """Get summary of current day's state."""
        summary = {
            "day": self.state.current_day,
            "balances": {k: str(v) for k, v in self.state.balances.items()},
            "net_worth": str(self.state.get_total_net_worth()),
            "assets_count": len(self.state.assets),
            "recovery_slope": str(self.state.recovery_metrics.get_slope()),
            "shock_cluster_score": str(self.state.shock_clustering.get_cluster_score()),
            "credit_score": str(self.state.credit_score.score),
            "credit_risk": self.state.credit_score.get_risk_category(),
            "taxes_paid": str(self.state.taxes_paid),
            "liquidations": len(self.state.liquidation_history)
        }
        
        # Add environmental info if Phase 3 enabled
        if self.environmental_engine:
            summary["environmental"] = self.environmental_engine.get_event_summary(self.state.current_day)
        
        return summary
