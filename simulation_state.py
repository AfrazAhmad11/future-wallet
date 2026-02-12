"""
Future Wallet - Simulation State Management
Deterministic state tracking for financial simulations.
Phase 2: Includes credit score, vibe calculator, and pet state.
"""

from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from copy import deepcopy
from enum import Enum
import json

# Phase 2 imports
try:
    from credit_score_module import CreditScoreMetrics
    from vibe_calculator import VibeCalculator, PetState
    PHASE2_AVAILABLE = True
except ImportError:
    # Phase 2 modules not yet available - use placeholders
    PHASE2_AVAILABLE = False
    CreditScoreMetrics = None
    VibeCalculator = None
    PetState = None


# Set decimal precision for financial calculations
getcontext().prec = 28


class AssetType(Enum):
    """Asset classification types."""
    LIQUID = "liquid"
    ILLIQUID = "illiquid"
    YIELD_GENERATING = "yield_generating"


@dataclass
class Asset:
    """Base asset representation."""
    name: str
    asset_type: AssetType
    value: Decimal
    currency: str = "USD"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self) -> None:
        """Ensure value is a Decimal."""
        if not isinstance(self.value, Decimal):
            self.value = Decimal(str(self.value))
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize asset to dictionary."""
        return {
            "name": self.name,
            "asset_type": self.asset_type.value,
            "value": str(self.value),
            "currency": self.currency,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Asset":
        """Deserialize asset from dictionary."""
        return cls(
            name=data["name"],
            asset_type=AssetType(data["asset_type"]),
            value=Decimal(data["value"]),
            currency=data["currency"],
            metadata=data.get("metadata", {})
        )


@dataclass
class RecoveryMetrics:
    """Tracks recovery slope after financial shocks."""
    window_days: int = 30
    daily_changes: List[Decimal] = field(default_factory=list)
    
    def update(self, net_change: Decimal) -> None:
        """Add a daily change observation."""
        self.daily_changes.append(net_change)
        if len(self.daily_changes) > self.window_days:
            self.daily_changes.pop(0)
    
    def get_slope(self) -> Decimal:
        """Calculate recovery slope (simple linear trend)."""
        if len(self.daily_changes) < 2:
            return Decimal("0")
        
        n = Decimal(len(self.daily_changes))
        x_sum = sum(Decimal(i) for i in range(len(self.daily_changes)))
        y_sum = sum(self.daily_changes)
        xy_sum = sum(Decimal(i) * val for i, val in enumerate(self.daily_changes))
        x2_sum = sum(Decimal(i) ** 2 for i in range(len(self.daily_changes)))
        
        denominator = n * x2_sum - x_sum ** 2
        if denominator == 0:
            return Decimal("0")
        
        slope = (n * xy_sum - x_sum * y_sum) / denominator
        return slope
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize metrics to dictionary."""
        return {
            "window_days": self.window_days,
            "daily_changes": [str(val) for val in self.daily_changes]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RecoveryMetrics":
        """Deserialize metrics from dictionary."""
        return cls(
            window_days=data["window_days"],
            daily_changes=[Decimal(val) for val in data["daily_changes"]]
        )


@dataclass
class ShockClustering:
    """Tracks clustering of financial shocks."""
    shock_threshold: Decimal = Decimal("0.05")  # 5% drop threshold
    window_days: int = 90
    shock_days: List[int] = field(default_factory=list)
    
    def record_shock(self, day: int, magnitude: Decimal) -> None:
        """Record a shock event if it exceeds threshold."""
        if magnitude <= -self.shock_threshold:
            self.shock_days.append(day)
            # Keep only recent shocks within window
            cutoff_day = day - self.window_days
            self.shock_days = [d for d in self.shock_days if d > cutoff_day]
    
    def get_cluster_score(self) -> Decimal:
        """Calculate shock clustering score (shocks per window)."""
        if not self.shock_days:
            return Decimal("0")
        return Decimal(len(self.shock_days)) / Decimal(self.window_days)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize clustering to dictionary."""
        return {
            "shock_threshold": str(self.shock_threshold),
            "window_days": self.window_days,
            "shock_days": self.shock_days
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ShockClustering":
        """Deserialize clustering from dictionary."""
        return cls(
            shock_threshold=Decimal(data["shock_threshold"]),
            window_days=data["window_days"],
            shock_days=data["shock_days"]
        )


# Phase 2 Credit Score is now in credit_score_module.py
# Keeping legacy CreditScore for backward compatibility
@dataclass
class CreditScore:
    """Legacy credit score tracker (Phase 1). Use CreditScoreMetrics for Phase 2."""
    score: Decimal = Decimal("700")
    min_score: Decimal = Decimal("300")
    max_score: Decimal = Decimal("850")
    payment_history: List[bool] = field(default_factory=list)
    utilization_rate: Decimal = Decimal("0")
    missed_payments: int = 0
    on_time_payments: int = 0
    
    def record_payment(self, on_time: bool) -> None:
        """Record a payment and update score."""
        self.payment_history.append(on_time)
        if on_time:
            self.on_time_payments += 1
            self.score += Decimal("2")
        else:
            self.missed_payments += 1
            self.score -= Decimal("35")
        if len(self.payment_history) > 24:
            old_payment = self.payment_history.pop(0)
            if old_payment:
                self.on_time_payments -= 1
            else:
                self.missed_payments -= 1
        self.score = max(self.min_score, min(self.max_score, self.score))
    
    def update_utilization(self, utilization: Decimal) -> None:
        """Update credit utilization and adjust score."""
        old_penalty = self._utilization_penalty(self.utilization_rate)
        new_penalty = self._utilization_penalty(utilization)
        self.score -= (new_penalty - old_penalty)
        self.utilization_rate = utilization
        self.score = max(self.min_score, min(self.max_score, self.score))
    
    def _utilization_penalty(self, utilization: Decimal) -> Decimal:
        """Calculate penalty based on utilization rate."""
        if utilization < Decimal("0.30"):
            return Decimal("0")
        elif utilization < Decimal("0.50"):
            return Decimal("10")
        elif utilization < Decimal("0.70"):
            return Decimal("30")
        else:
            return Decimal("60")
    
    def get_risk_category(self) -> str:
        """Get credit risk category."""
        if self.score >= Decimal("740"):
            return "excellent"
        elif self.score >= Decimal("670"):
            return "good"
        elif self.score >= Decimal("580"):
            return "fair"
        else:
            return "poor"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "score": str(self.score),
            "min_score": str(self.min_score),
            "max_score": str(self.max_score),
            "payment_history": self.payment_history,
            "utilization_rate": str(self.utilization_rate),
            "missed_payments": self.missed_payments,
            "on_time_payments": self.on_time_payments
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CreditScore":
        """Deserialize credit score from dictionary."""
        credit = cls()
        credit.score = Decimal(data.get("score", "700"))
        credit.min_score = Decimal(data.get("min_score", "300"))
        credit.max_score = Decimal(data.get("max_score", "850"))
        credit.payment_history = data.get("payment_history", [])
        credit.utilization_rate = Decimal(data.get("utilization_rate", "0"))
        credit.missed_payments = data.get("missed_payments", 0)
        credit.on_time_payments = data.get("on_time_payments", 0)
        return credit


class TaxBracket:
    """Progressive tax bracket calculator."""
    
    def __init__(self, brackets: Optional[List[tuple[Decimal, Decimal]]] = None) -> None:
        """
        Initialize tax brackets.
        
        Args:
            brackets: List of (threshold, rate) tuples for progressive taxation
                     Default is US-style progressive brackets
        """
        if brackets is None:
            # Default US-style progressive tax brackets (simplified)
            self.brackets = [
                (Decimal("0"), Decimal("0.10")),      # 10% up to $10k
                (Decimal("10000"), Decimal("0.12")),  # 12% from $10k-$40k
                (Decimal("40000"), Decimal("0.22")),  # 22% from $40k-$85k
                (Decimal("85000"), Decimal("0.24")),  # 24% from $85k-$160k
                (Decimal("160000"), Decimal("0.32")), # 32% from $160k-$200k
                (Decimal("200000"), Decimal("0.35")), # 35% from $200k+
            ]
        else:
            self.brackets = sorted(brackets, key=lambda x: x[0])
    
    def calculate_tax(self, amount: Decimal) -> Decimal:
        """
        Calculate progressive tax on amount.
        
        Args:
            amount: Income amount to tax
            
        Returns:
            Total tax owed
        """
        if amount <= 0:
            return Decimal("0")
        
        total_tax = Decimal("0")
        remaining = amount
        
        for i, (threshold, rate) in enumerate(self.brackets):
            if remaining <= 0:
                break
            
            # Find upper bound of this bracket
            if i + 1 < len(self.brackets):
                upper_bound = self.brackets[i + 1][0]
                bracket_size = upper_bound - threshold
            else:
                bracket_size = remaining
            
            # Calculate taxable amount in this bracket
            if amount > threshold:
                taxable_in_bracket = min(remaining, bracket_size)
                total_tax += taxable_in_bracket * rate
                remaining -= taxable_in_bracket
        
        return total_tax
    
    def get_effective_rate(self, amount: Decimal) -> Decimal:
        """Calculate effective tax rate."""
        if amount <= 0:
            return Decimal("0")
        return self.calculate_tax(amount) / amount


class ExchangeRateManager:
    """Manages multi-currency exchange rates with deterministic fluctuation."""
    
    def __init__(self, seed: int, base_currency: str = "USD") -> None:
        """
        Initialize exchange rate manager.
        
        Args:
            seed: Random seed for deterministic rate fluctuation
            base_currency: Base currency for conversions
        """
        self.seed = seed
        self.base_currency = base_currency
        
        # Base rates (relative to USD)
        self.base_rates: Dict[str, Decimal] = {
            "USD": Decimal("1.0"),
            "EUR": Decimal("0.85"),
            "GBP": Decimal("0.73"),
            "JPY": Decimal("110.0"),
            "CAD": Decimal("1.25"),
        }
        
        # Current rates (fluctuate daily)
        self.current_rates: Dict[str, Decimal] = self.base_rates.copy()
        
        # Rate history for determinism verification
        self.rate_history: List[Dict[str, Decimal]] = []
        
        # Initialize RNG
        import random
        self.rng = random.Random(seed)
    
    def update_rates(self, day: int) -> None:
        """
        Update exchange rates for a new day with deterministic fluctuation.
        
        Args:
            day: Current simulation day
        """
        # Reset RNG to ensure determinism based on day
        self.rng.seed(self.seed + day)
        
        for currency in self.base_rates:
            if currency == self.base_currency:
                continue
            
            # Generate deterministic daily fluctuation (-1% to +1%)
            fluctuation = Decimal(str(self.rng.uniform(-0.01, 0.01)))
            base_rate = self.base_rates[currency]
            
            # Apply fluctuation
            new_rate = base_rate * (Decimal("1") + fluctuation)
            self.current_rates[currency] = new_rate
        
        # Store in history
        self.rate_history.append(self.current_rates.copy())
    
    def convert(
        self, 
        amount: Decimal, 
        from_currency: str, 
        to_currency: str
    ) -> Decimal:
        """
        Convert amount between currencies at current rates.
        
        Args:
            amount: Amount to convert
            from_currency: Source currency
            to_currency: Target currency
            
        Returns:
            Converted amount
        """
        if from_currency == to_currency:
            return amount
        
        if from_currency not in self.current_rates:
            raise ValueError(f"Unknown currency: {from_currency}")
        if to_currency not in self.current_rates:
            raise ValueError(f"Unknown currency: {to_currency}")
        
        # Convert to base currency first, then to target
        amount_in_base = amount / self.current_rates[from_currency]
        amount_in_target = amount_in_base * self.current_rates[to_currency]
        
        return amount_in_target
    
    def get_rate(self, from_currency: str, to_currency: str) -> Decimal:
        """Get current exchange rate between two currencies."""
        if from_currency == to_currency:
            return Decimal("1")
        return self.convert(Decimal("1"), from_currency, to_currency)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize exchange rate manager."""
        return {
            "seed": self.seed,
            "base_currency": self.base_currency,
            "base_rates": {k: str(v) for k, v in self.base_rates.items()},
            "current_rates": {k: str(v) for k, v in self.current_rates.items()}
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExchangeRateManager":
        """Deserialize exchange rate manager."""
        manager = cls(data["seed"], data["base_currency"])
        manager.base_rates = {k: Decimal(v) for k, v in data["base_rates"].items()}
        manager.current_rates = {k: Decimal(v) for k, v in data["current_rates"].items()}
        return manager


class SimulationState:
    """
    Core simulation state tracker.
    Maintains balances, assets, metrics, and metadata for deterministic simulation.
    """
    
    def __init__(
        self,
        seed: int,
        initial_balances: Optional[Dict[str, Decimal]] = None,
        initial_assets: Optional[List[Asset]] = None,
        start_day: int = 0,
        base_currency: str = "USD"
    ) -> None:
        """
        Initialize simulation state.
        
        Args:
            seed: Random seed for deterministic behavior
            initial_balances: Initial currency balances
            initial_assets: Initial asset holdings
            start_day: Starting day index
            base_currency: Base currency for conversions
        """
        self.seed: int = seed
        self.current_day: int = start_day
        self.base_currency: str = base_currency
        
        # Financial state
        self.balances: Dict[str, Decimal] = initial_balances or {"USD": Decimal("0")}
        self.assets: Dict[str, Asset] = {}
        if initial_assets:
            for asset in initial_assets:
                self.assets[asset.name] = asset
        
        # Metrics
        self.recovery_metrics = RecoveryMetrics()
        self.shock_clustering = ShockClustering()
        
        # Credit score tracking
        self.credit_score = CreditScore()
        
        # Tax system
        self.tax_bracket = TaxBracket()
        self.taxes_paid: Decimal = Decimal("0")
        self.taxable_income_ytd: Decimal = Decimal("0")
        
        # Exchange rate manager
        self.exchange_rate_manager = ExchangeRateManager(seed, base_currency)
        
        # Auto-liquidation tracking
        self.liquidation_history: List[Dict[str, Any]] = []
        
        # Ensure all balances are Decimal
        self.balances = {
            currency: Decimal(str(amount)) if not isinstance(amount, Decimal) else amount
            for currency, amount in self.balances.items()
        }
    
    def get_balance(self, currency: str = "USD") -> Decimal:
        """Get current balance for a currency."""
        return self.balances.get(currency, Decimal("0"))
    
    def update_balance(self, currency: str, amount: Decimal, operation: str = "add") -> None:
        """
        Update currency balance.
        
        Args:
            currency: Currency code
            amount: Amount to add/subtract
            operation: 'add' or 'set'
        """
        if not isinstance(amount, Decimal):
            amount = Decimal(str(amount))
        
        if operation == "add":
            current = self.balances.get(currency, Decimal("0"))
            self.balances[currency] = current + amount
        elif operation == "set":
            self.balances[currency] = amount
        else:
            raise ValueError(f"Invalid operation: {operation}")
    
    def add_asset(self, asset: Asset) -> None:
        """Add or update an asset."""
        self.assets[asset.name] = asset
    
    def remove_asset(self, asset_name: str) -> Optional[Asset]:
        """Remove and return an asset."""
        return self.assets.pop(asset_name, None)
    
    def get_total_net_worth(self, currency: str = "USD") -> Decimal:
        """Calculate total net worth in specified currency."""
        total = self.balances.get(currency, Decimal("0"))
        
        # Add asset values (assuming same currency for now)
        for asset in self.assets.values():
            if asset.currency == currency:
                total += asset.value
        
        return total
    
    def update_metrics(self, net_change: Decimal) -> None:
        """Update rolling metrics with daily changes."""
        self.recovery_metrics.update(net_change)
        
        # Check for shock
        if net_change < 0:
            previous_worth = self.get_total_net_worth()
            if previous_worth > 0:
                shock_magnitude = net_change / previous_worth
                self.shock_clustering.record_shock(self.current_day, shock_magnitude)
    
    def advance_day(self) -> None:
        """Advance simulation by one day."""
        self.current_day += 1
    
    def auto_liquidate(self, deficit: Decimal) -> Decimal:
        """
        Automatically liquidate assets to cover deficit.
        Priority: Liquid -> Yield-generating -> Illiquid (with 10% penalty).
        
        Args:
            deficit: Amount needed to cover (positive value)
            
        Returns:
            Amount successfully liquidated
        """
        if deficit <= 0:
            return Decimal("0")
        
        liquidated = Decimal("0")
        remaining_deficit = deficit
        
        # Priority order with penalties
        liquidation_order = [
            (AssetType.LIQUID, Decimal("0")),           # No penalty
            (AssetType.YIELD_GENERATING, Decimal("0")), # No penalty
            (AssetType.ILLIQUID, Decimal("0.10"))       # 10% penalty
        ]
        
        for asset_type, penalty in liquidation_order:
            if remaining_deficit <= 0:
                break
            
            # Find assets of this type
            assets_to_sell = [
                (name, asset) for name, asset in self.assets.items()
                if asset.asset_type == asset_type
            ]
            
            # Sort by value (sell smallest first for liquidity preservation)
            assets_to_sell.sort(key=lambda x: x[1].value)
            
            for asset_name, asset in assets_to_sell:
                if remaining_deficit <= 0:
                    break
                
                # Calculate net proceeds after penalty
                net_value = asset.value * (Decimal("1") - penalty)
                
                # Sell asset
                sale_amount = min(net_value, remaining_deficit)
                
                if sale_amount >= net_value:
                    # Sell entire asset
                    self.remove_asset(asset_name)
                    proceeds = net_value
                else:
                    # Partial sale (reduce asset value)
                    asset.value -= sale_amount / (Decimal("1") - penalty)
                    proceeds = sale_amount
                
                # Add proceeds to base currency
                self.update_balance(asset.currency, proceeds, "add")
                liquidated += proceeds
                remaining_deficit -= proceeds
                
                # Record liquidation
                self.liquidation_history.append({
                    "day": self.current_day,
                    "asset": asset_name,
                    "asset_type": asset_type.value,
                    "amount": str(proceeds),
                    "penalty": str(penalty),
                    "reason": "auto_liquidation"
                })
        
        return liquidated
    
    def convert_balance(
        self, 
        amount: Decimal, 
        from_currency: str, 
        to_currency: str
    ) -> None:
        """
        Convert balance between currencies at current exchange rate.
        
        Args:
            amount: Amount to convert from source currency
            from_currency: Source currency
            to_currency: Target currency
        """
        if from_currency == to_currency:
            return
        
        # Check sufficient balance
        if self.get_balance(from_currency) < amount:
            raise ValueError(
                f"Insufficient {from_currency} balance for conversion"
            )
        
        # Perform conversion
        converted = self.exchange_rate_manager.convert(
            amount, from_currency, to_currency
        )
        
        # Update balances
        self.update_balance(from_currency, -amount, "add")
        self.update_balance(to_currency, converted, "add")
    
    def take_snapshot(self) -> Dict[str, Any]:
        """
        Create a deep, immutable snapshot of current state.
        
        Returns:
            Dictionary containing complete state snapshot
        """
        snapshot = {
            "seed": self.seed,
            "current_day": self.current_day,
            "base_currency": self.base_currency,
            "balances": {currency: str(amount) for currency, amount in self.balances.items()},
            "assets": {name: asset.to_dict() for name, asset in self.assets.items()},
            "recovery_metrics": self.recovery_metrics.to_dict(),
            "shock_clustering": self.shock_clustering.to_dict(),
            "credit_score": self.credit_score.to_dict(),
            "taxes_paid": str(self.taxes_paid),
            "taxable_income_ytd": str(self.taxable_income_ytd),
            "exchange_rates": self.exchange_rate_manager.to_dict(),
            "liquidation_history": self.liquidation_history.copy()
        }
        return deepcopy(snapshot)
    
    def restore_snapshot(self, snapshot: Dict[str, Any]) -> None:
        """
        Restore state from a snapshot.
        
        Args:
            snapshot: Previously saved snapshot dictionary
        """
        self.seed = snapshot["seed"]
        self.current_day = snapshot["current_day"]
        self.base_currency = snapshot.get("base_currency", "USD")
        self.balances = {
            currency: Decimal(amount) 
            for currency, amount in snapshot["balances"].items()
        }
        self.assets = {
            name: Asset.from_dict(asset_data)
            for name, asset_data in snapshot["assets"].items()
        }
        self.recovery_metrics = RecoveryMetrics.from_dict(snapshot["recovery_metrics"])
        self.shock_clustering = ShockClustering.from_dict(snapshot["shock_clustering"])
        
        # Restore Phase 2 fields
        if "credit_score" in snapshot:
            self.credit_score = CreditScore.from_dict(snapshot["credit_score"])
        else:
            self.credit_score = CreditScore()
        
        self.taxes_paid = Decimal(snapshot.get("taxes_paid", "0"))
        self.taxable_income_ytd = Decimal(snapshot.get("taxable_income_ytd", "0"))
        
        if "exchange_rates" in snapshot:
            self.exchange_rate_manager = ExchangeRateManager.from_dict(snapshot["exchange_rates"])
        else:
            self.exchange_rate_manager = ExchangeRateManager(self.seed, self.base_currency)
        
        self.liquidation_history = snapshot.get("liquidation_history", [])
    
    def to_dict(self) -> Dict[str, Any]:
        """Export state as dictionary (same as snapshot)."""
        return self.take_snapshot()
    
    def __repr__(self) -> str:
        """String representation of state."""
        return (
            f"SimulationState(day={self.current_day}, "
            f"balances={dict(self.balances)}, "
            f"assets={len(self.assets)}, "
            f"net_worth={self.get_total_net_worth()})"
        )
