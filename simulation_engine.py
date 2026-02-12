"""
Future Wallet - Simulation Engine
Deterministic daily ticker and event processing.
"""

from decimal import Decimal
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
import random
from enum import Enum

from simulation_state import SimulationState, Asset, AssetType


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
    
    def __post_init__(self) -> None:
        """Ensure amount is Decimal."""
        if not isinstance(self.amount, Decimal):
            self.amount = Decimal(str(self.amount))


@dataclass
class RecurringEvent:
    """Template for recurring financial events."""
    event_type: EventType
    amount: Decimal
    frequency_days: int  # How often it occurs
    start_day: int = 0
    end_day: Optional[int] = None
    currency: str = "USD"
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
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
    interest_rate: Decimal  # Annual rate as decimal (e.g., 0.05 for 5%)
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
    Deterministic financial simulation engine.
    Iterates through daily timeline and processes events.
    """
    
    def __init__(
        self,
        seed: int,
        inputs: SimulationInputs,
        horizon_days: int,
        event_processors: Optional[Dict[EventType, Callable]] = None
    ) -> None:
        """
        Initialize simulation engine.
        
        Args:
            seed: Random seed for deterministic behavior
            inputs: Structured simulation inputs
            horizon_days: Number of days to simulate
            event_processors: Custom event processing functions
        """
        self.seed = seed
        self.horizon_days = horizon_days
        self.inputs = inputs
        
        # Initialize random with seed for deterministic behavior
        self.rng = random.Random(seed)
        
        # Initialize state
        self.state = SimulationState(
            seed=seed,
            initial_balances=inputs.initial_balances,
            initial_assets=inputs.initial_assets,
            start_day=0
        )
        
        # Event processors (can be customized)
        self.event_processors = event_processors or self._default_event_processors()
        
        # History tracking
        self.event_history: List[FinancialEvent] = []
        self.snapshots: Dict[int, Dict[str, Any]] = {}
        
        # Pre-compute liability events
        self._liability_events = self._generate_liability_events()
    
    def _default_event_processors(self) -> Dict[EventType, Callable]:
        """Default event processing functions."""
        return {
            EventType.INCOME: self._process_income,
            EventType.EXPENSE: self._process_expense,
            EventType.LIABILITY_PAYMENT: self._process_liability_payment,
            EventType.ASSET_PURCHASE: self._process_asset_purchase,
            EventType.ASSET_SALE: self._process_asset_sale,
            EventType.YIELD_DISTRIBUTION: self._process_yield_distribution,
        }
    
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
                    metadata={"liability_name": liability.name}
                ))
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
                    metadata=recurring.metadata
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
                    metadata=recurring.metadata
                ))
        
        # One-time events
        events.extend([e for e in self.inputs.one_time_events if e.day == day])
        
        # Liability payments
        events.extend([e for e in self._liability_events if e.day == day])
        
        # Sort events by type for deterministic ordering
        events.sort(key=lambda e: e.event_type.value)
        
        return events
    
    def _process_income(self, event: FinancialEvent) -> None:
        """Process income event."""
        self.state.update_balance(event.currency, event.amount, operation="add")
    
    def _process_expense(self, event: FinancialEvent) -> None:
        """Process expense event."""
        self.state.update_balance(event.currency, -event.amount, operation="add")
    
    def _process_liability_payment(self, event: FinancialEvent) -> None:
        """Process liability payment event."""
        self.state.update_balance(event.currency, -event.amount, operation="add")
    
    def _process_asset_purchase(self, event: FinancialEvent) -> None:
        """Process asset purchase event."""
        asset_data = event.metadata
        asset = Asset(
            name=asset_data.get("name", f"Asset_{self.state.current_day}"),
            asset_type=AssetType(asset_data.get("asset_type", "liquid")),
            value=event.amount,
            currency=event.currency,
            metadata=asset_data
        )
        self.state.add_asset(asset)
        self.state.update_balance(event.currency, -event.amount, operation="add")
    
    def _process_asset_sale(self, event: FinancialEvent) -> None:
        """Process asset sale event."""
        asset_name = event.metadata.get("asset_name")
        if asset_name and asset_name in self.state.assets:
            asset = self.state.remove_asset(asset_name)
            if asset:
                self.state.update_balance(event.currency, event.amount, operation="add")
    
    def _process_yield_distribution(self, event: FinancialEvent) -> None:
        """Process yield distribution from assets."""
        self.state.update_balance(event.currency, event.amount, operation="add")
    
    def run_day(self, day: int) -> Decimal:
        """
        Execute all events for a single day.
        
        Args:
            day: Day index to simulate
            
        Returns:
            Net change in net worth for the day
        """
        # Record net worth before day
        net_worth_before = self.state.get_total_net_worth()
        
        # Get and process all events for this day
        events = self._get_events_for_day(day)
        
        for event in events:
            processor = self.event_processors.get(event.event_type)
            if processor:
                processor(event)
                self.event_history.append(event)
        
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
        return {
            "day": self.state.current_day,
            "balances": {k: str(v) for k, v in self.state.balances.items()},
            "net_worth": str(self.state.get_total_net_worth()),
            "assets_count": len(self.state.assets),
            "recovery_slope": str(self.state.recovery_metrics.get_slope()),
            "shock_cluster_score": str(self.state.shock_clustering.get_cluster_score())
        }
