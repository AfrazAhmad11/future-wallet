"""
Future Wallet - Phase 3: Environmental Engine
World events and global economic multipliers.
"""

from decimal import Decimal
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import random


class WorldEventType(Enum):
    """Types of global economic events."""
    NORMAL = "normal"
    INFLATION = "inflation"
    RECESSION = "recession"
    BOOM = "boom"
    STAGFLATION = "stagflation"
    DEFLATION = "deflation"
    BULL_MARKET = "bull_market"
    BEAR_MARKET = "bear_market"
    CRISIS = "crisis"


@dataclass
class WorldEvent:
    """Represents a global economic event affecting the simulation."""
    event_type: WorldEventType
    start_day: int
    duration_days: int
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_active(self, day: int) -> bool:
        """Check if event is active on given day."""
        return self.start_day <= day < (self.start_day + self.duration_days)
    
    def days_remaining(self, day: int) -> int:
        """Get days remaining in event."""
        if not self.is_active(day):
            return 0
        return (self.start_day + self.duration_days) - day


@dataclass
class GlobalMultiplier:
    """
    Global multipliers affecting various aspects of the simulation.
    Applied based on current world events.
    """
    
    # Economic multipliers
    income_multiplier: Decimal = Decimal("1.0")
    expense_multiplier: Decimal = Decimal("1.0")
    tax_multiplier: Decimal = Decimal("1.0")
    
    # Asset multipliers
    yield_multiplier: Decimal = Decimal("1.0")
    asset_value_multiplier: Decimal = Decimal("1.0")
    liquidation_penalty_multiplier: Decimal = Decimal("1.0")
    
    # Interest rate multipliers
    interest_rate_multiplier: Decimal = Decimal("1.0")
    credit_score_impact: Decimal = Decimal("0.0")  # Additive modifier
    
    # Exchange rate volatility
    exchange_rate_volatility: Decimal = Decimal("1.0")
    
    def __post_init__(self) -> None:
        """Ensure all multipliers are Decimal."""
        for field_name in self.__dataclass_fields__:
            value = getattr(self, field_name)
            if not isinstance(value, Decimal):
                setattr(self, field_name, Decimal(str(value)))
    
    def apply_to_income(self, amount: Decimal) -> Decimal:
        """Apply income multiplier."""
        return amount * self.income_multiplier
    
    def apply_to_expense(self, amount: Decimal) -> Decimal:
        """Apply expense multiplier."""
        return amount * self.expense_multiplier
    
    def apply_to_tax(self, amount: Decimal) -> Decimal:
        """Apply tax multiplier."""
        return amount * self.tax_multiplier
    
    def apply_to_yield(self, amount: Decimal) -> Decimal:
        """Apply yield multiplier."""
        return amount * self.yield_multiplier
    
    def apply_to_asset_value(self, value: Decimal) -> Decimal:
        """Apply asset value multiplier."""
        return value * self.asset_value_multiplier
    
    def to_dict(self) -> Dict[str, str]:
        """Serialize to dictionary."""
        return {
            field_name: str(getattr(self, field_name))
            for field_name in self.__dataclass_fields__
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "GlobalMultiplier":
        """Deserialize from dictionary."""
        kwargs = {
            field_name: Decimal(data.get(field_name, "1.0" if "multiplier" in field_name else "0.0"))
            for field_name in cls.__dataclass_fields__
        }
        return cls(**kwargs)


class EnvironmentalEngine:
    """
    Manages world events and their impact on global multipliers.
    Provides deterministic environmental changes to the simulation.
    """
    
    def __init__(self, seed: int) -> None:
        """
        Initialize environmental engine.
        
        Args:
            seed: Random seed for deterministic event generation
        """
        self.seed = seed
        self.rng = random.Random(seed)
        
        # Active events
        self.active_events: List[WorldEvent] = []
        
        # Event history
        self.event_history: List[WorldEvent] = []
        
        # Current multipliers
        self.current_multipliers = GlobalMultiplier()
        
        # Predefined event multipliers
        self.event_multipliers: Dict[WorldEventType, GlobalMultiplier] = self._initialize_event_multipliers()
    
    def _initialize_event_multipliers(self) -> Dict[WorldEventType, GlobalMultiplier]:
        """Define multipliers for each event type."""
        return {
            WorldEventType.NORMAL: GlobalMultiplier(
                income_multiplier=Decimal("1.0"),
                expense_multiplier=Decimal("1.0"),
                tax_multiplier=Decimal("1.0"),
                yield_multiplier=Decimal("1.0"),
                asset_value_multiplier=Decimal("1.0"),
                liquidation_penalty_multiplier=Decimal("1.0"),
                interest_rate_multiplier=Decimal("1.0"),
                credit_score_impact=Decimal("0.0"),
                exchange_rate_volatility=Decimal("1.0")
            ),
            
            WorldEventType.INFLATION: GlobalMultiplier(
                income_multiplier=Decimal("1.02"),  # Wages lag inflation
                expense_multiplier=Decimal("1.15"),  # Costs rise faster
                tax_multiplier=Decimal("1.0"),
                yield_multiplier=Decimal("0.95"),  # Real yields decline
                asset_value_multiplier=Decimal("1.05"),  # Nominal appreciation
                liquidation_penalty_multiplier=Decimal("1.1"),  # Harder to sell
                interest_rate_multiplier=Decimal("1.3"),  # Rates rise
                credit_score_impact=Decimal("-5.0"),  # Stress on borrowers
                exchange_rate_volatility=Decimal("1.5")
            ),
            
            WorldEventType.RECESSION: GlobalMultiplier(
                income_multiplier=Decimal("0.9"),  # Job losses, wage cuts
                expense_multiplier=Decimal("0.95"),  # Reduced spending
                tax_multiplier=Decimal("0.95"),  # Some tax relief
                yield_multiplier=Decimal("0.5"),  # Poor investment returns
                asset_value_multiplier=Decimal("0.85"),  # Asset depreciation
                liquidation_penalty_multiplier=Decimal("1.3"),  # Fire sale pricing
                interest_rate_multiplier=Decimal("0.7"),  # Lower rates
                credit_score_impact=Decimal("-10.0"),  # Payment difficulties
                exchange_rate_volatility=Decimal("2.0")
            ),
            
            WorldEventType.BOOM: GlobalMultiplier(
                income_multiplier=Decimal("1.15"),  # Rising wages
                expense_multiplier=Decimal("1.05"),  # Lifestyle inflation
                tax_multiplier=Decimal("1.1"),  # Higher tax burden
                yield_multiplier=Decimal("1.3"),  # Strong returns
                asset_value_multiplier=Decimal("1.2"),  # Asset appreciation
                liquidation_penalty_multiplier=Decimal("0.9"),  # Easy to sell
                interest_rate_multiplier=Decimal("1.1"),  # Rates rise moderately
                credit_score_impact=Decimal("5.0"),  # Easy payments
                exchange_rate_volatility=Decimal("0.8")
            ),
            
            WorldEventType.STAGFLATION: GlobalMultiplier(
                income_multiplier=Decimal("0.95"),  # Stagnant wages
                expense_multiplier=Decimal("1.2"),  # High inflation
                tax_multiplier=Decimal("1.05"),
                yield_multiplier=Decimal("0.7"),  # Poor returns
                asset_value_multiplier=Decimal("0.95"),  # Stagnant assets
                liquidation_penalty_multiplier=Decimal("1.2"),
                interest_rate_multiplier=Decimal("1.4"),  # Very high rates
                credit_score_impact=Decimal("-15.0"),  # Severe stress
                exchange_rate_volatility=Decimal("2.5")
            ),
            
            WorldEventType.DEFLATION: GlobalMultiplier(
                income_multiplier=Decimal("0.95"),  # Wage deflation
                expense_multiplier=Decimal("0.9"),  # Falling prices
                tax_multiplier=Decimal("0.9"),
                yield_multiplier=Decimal("1.1"),  # Real yields rise
                asset_value_multiplier=Decimal("0.9"),  # Nominal decline
                liquidation_penalty_multiplier=Decimal("1.15"),
                interest_rate_multiplier=Decimal("0.5"),  # Near-zero rates
                credit_score_impact=Decimal("-5.0"),
                exchange_rate_volatility=Decimal("1.2")
            ),
            
            WorldEventType.BULL_MARKET: GlobalMultiplier(
                income_multiplier=Decimal("1.1"),
                expense_multiplier=Decimal("1.05"),
                tax_multiplier=Decimal("1.15"),  # Capital gains taxes
                yield_multiplier=Decimal("1.5"),  # Excellent returns
                asset_value_multiplier=Decimal("1.25"),  # Strong appreciation
                liquidation_penalty_multiplier=Decimal("0.85"),
                interest_rate_multiplier=Decimal("1.0"),
                credit_score_impact=Decimal("3.0"),
                exchange_rate_volatility=Decimal("0.9")
            ),
            
            WorldEventType.BEAR_MARKET: GlobalMultiplier(
                income_multiplier=Decimal("0.98"),
                expense_multiplier=Decimal("0.98"),
                tax_multiplier=Decimal("0.9"),  # Loss harvesting
                yield_multiplier=Decimal("0.4"),  # Poor returns
                asset_value_multiplier=Decimal("0.75"),  # Steep decline
                liquidation_penalty_multiplier=Decimal("1.4"),  # Panic selling
                interest_rate_multiplier=Decimal("0.8"),
                credit_score_impact=Decimal("-8.0"),
                exchange_rate_volatility=Decimal("1.8")
            ),
            
            WorldEventType.CRISIS: GlobalMultiplier(
                income_multiplier=Decimal("0.8"),  # Severe job losses
                expense_multiplier=Decimal("1.3"),  # Panic buying
                tax_multiplier=Decimal("0.8"),  # Emergency relief
                yield_multiplier=Decimal("0.2"),  # Markets frozen
                asset_value_multiplier=Decimal("0.6"),  # Crash
                liquidation_penalty_multiplier=Decimal("1.6"),  # Fire sales
                interest_rate_multiplier=Decimal("0.3"),  # Emergency cuts
                credit_score_impact=Decimal("-25.0"),  # Widespread defaults
                exchange_rate_volatility=Decimal("3.0")
            )
        }
    
    def add_event(self, event: WorldEvent) -> None:
        """Add a new world event."""
        self.active_events.append(event)
        self.event_history.append(event)
    
    def generate_random_event(self, day: int, duration_days: int = 90) -> WorldEvent:
        """
        Generate a random world event.
        
        Args:
            day: Day when event starts
            duration_days: How long the event lasts
            
        Returns:
            Generated WorldEvent
        """
        # Weights for different event types (adjust for realism)
        event_weights = {
            WorldEventType.NORMAL: 40,
            WorldEventType.INFLATION: 15,
            WorldEventType.RECESSION: 10,
            WorldEventType.BOOM: 12,
            WorldEventType.STAGFLATION: 3,
            WorldEventType.DEFLATION: 5,
            WorldEventType.BULL_MARKET: 8,
            WorldEventType.BEAR_MARKET: 5,
            WorldEventType.CRISIS: 2
        }
        
        events = list(event_weights.keys())
        weights = list(event_weights.values())
        
        event_type = self.rng.choices(events, weights=weights)[0]
        
        descriptions = {
            WorldEventType.NORMAL: "Stable economic conditions",
            WorldEventType.INFLATION: "Rising prices across the economy",
            WorldEventType.RECESSION: "Economic contraction and job losses",
            WorldEventType.BOOM: "Strong economic growth",
            WorldEventType.STAGFLATION: "High inflation with stagnant growth",
            WorldEventType.DEFLATION: "Falling prices and economic slowdown",
            WorldEventType.BULL_MARKET: "Rising stock market",
            WorldEventType.BEAR_MARKET: "Declining stock market",
            WorldEventType.CRISIS: "Severe economic crisis"
        }
        
        return WorldEvent(
            event_type=event_type,
            start_day=day,
            duration_days=duration_days,
            description=descriptions[event_type]
        )
    
    def update_multipliers(self, day: int) -> None:
        """
        Update global multipliers based on active events.
        
        Args:
            day: Current simulation day
        """
        # Remove expired events
        self.active_events = [e for e in self.active_events if e.is_active(day)]
        
        if not self.active_events:
            # No active events - use NORMAL
            self.current_multipliers = self.event_multipliers[WorldEventType.NORMAL]
            return
        
        # Combine multipliers from all active events
        # Take the most impactful (furthest from 1.0) for each field
        combined = GlobalMultiplier()
        
        for event in self.active_events:
            event_mult = self.event_multipliers[event.event_type]
            
            # For each multiplier field, take the most extreme value
            for field_name in combined.__dataclass_fields__:
                current = getattr(combined, field_name)
                event_value = getattr(event_mult, field_name)
                
                if "multiplier" in field_name:
                    # For multipliers, take furthest from 1.0
                    if abs(event_value - Decimal("1.0")) > abs(current - Decimal("1.0")):
                        setattr(combined, field_name, event_value)
                else:
                    # For additive impacts (credit_score_impact), sum them
                    setattr(combined, field_name, current + event_value)
        
        self.current_multipliers = combined
    
    def get_current_multipliers(self) -> GlobalMultiplier:
        """Get current global multipliers."""
        return self.current_multipliers
    
    def get_active_events(self) -> List[WorldEvent]:
        """Get list of currently active events."""
        return self.active_events.copy()
    
    def get_event_summary(self, day: int) -> Dict[str, Any]:
        """
        Get summary of environmental state.
        
        Args:
            day: Current simulation day
            
        Returns:
            Dictionary with event summary
        """
        return {
            "day": day,
            "active_events": [
                {
                    "type": e.event_type.value,
                    "description": e.description,
                    "days_remaining": e.days_remaining(day)
                }
                for e in self.active_events
            ],
            "multipliers": self.current_multipliers.to_dict()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize environmental engine state."""
        return {
            "seed": self.seed,
            "active_events": [
                {
                    "event_type": e.event_type.value,
                    "start_day": e.start_day,
                    "duration_days": e.duration_days,
                    "description": e.description,
                    "metadata": e.metadata
                }
                for e in self.active_events
            ],
            "current_multipliers": self.current_multipliers.to_dict()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EnvironmentalEngine":
        """Deserialize environmental engine from dictionary."""
        engine = cls(seed=data["seed"])
        
        # Restore active events
        for event_data in data["active_events"]:
            event = WorldEvent(
                event_type=WorldEventType(event_data["event_type"]),
                start_day=event_data["start_day"],
                duration_days=event_data["duration_days"],
                description=event_data["description"],
                metadata=event_data.get("metadata", {})
            )
            engine.active_events.append(event)
        
        # Restore multipliers
        engine.current_multipliers = GlobalMultiplier.from_dict(data["current_multipliers"])
        
        return engine
