"""
Future Wallet - Tax Calculator
Progressive taxation with realized vs unrealized gains distinction.
Maintains decimal.Decimal precision throughout.
"""

from decimal import Decimal
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class TaxBracket:
    """Progressive tax bracket definition."""
    lower_bound: Decimal
    upper_bound: Decimal  # Use Decimal('inf') for top bracket
    rate: Decimal
    
    def __post_init__(self) -> None:
        """Ensure all values are Decimal."""
        if not isinstance(self.lower_bound, Decimal):
            self.lower_bound = Decimal(str(self.lower_bound))
        if not isinstance(self.upper_bound, Decimal):
            self.upper_bound = Decimal(str(self.upper_bound))
        if not isinstance(self.rate, Decimal):
            self.rate = Decimal(str(self.rate))


class TaxCalculator:
    """
    Calculates progressive taxes on income and realized gains.
    
    Key Features:
    - Progressive tax brackets for income and capital gains
    - Distinction between realized (taxable) and unrealized (non-taxable) gains
    - Annual tracking with year-end reset
    - Decimal precision throughout
    """
    
    # US-style progressive income tax brackets (example - can be customized)
    DEFAULT_INCOME_TAX_BRACKETS = [
        TaxBracket(Decimal("0"), Decimal("10000"), Decimal("0.10")),      # 10% on first $10k
        TaxBracket(Decimal("10000"), Decimal("40000"), Decimal("0.12")),  # 12% on $10k-$40k
        TaxBracket(Decimal("40000"), Decimal("85000"), Decimal("0.22")),  # 22% on $40k-$85k
        TaxBracket(Decimal("85000"), Decimal("inf"), Decimal("0.24")),    # 24% on $85k+
    ]
    
    # Capital gains tax brackets (long-term)
    DEFAULT_CAPITAL_GAINS_TAX_BRACKETS = [
        TaxBracket(Decimal("0"), Decimal("40000"), Decimal("0.00")),       # 0% on first $40k
        TaxBracket(Decimal("40000"), Decimal("441450"), Decimal("0.15")),  # 15% on $40k-$441k
        TaxBracket(Decimal("441450"), Decimal("inf"), Decimal("0.20")),    # 20% on $441k+
    ]
    
    def __init__(
        self,
        income_brackets: List[TaxBracket] = None,
        capital_gains_brackets: List[TaxBracket] = None
    ):
        """
        Initialize tax calculator.
        
        Args:
            income_brackets: Custom income tax brackets (optional)
            capital_gains_brackets: Custom capital gains brackets (optional)
        """
        self.income_brackets = income_brackets or self.DEFAULT_INCOME_TAX_BRACKETS
        self.capital_gains_brackets = capital_gains_brackets or self.DEFAULT_CAPITAL_GAINS_TAX_BRACKETS
        
        # Annual accumulators
        self.annual_income_accumulated = Decimal("0")
        self.annual_realized_gains = Decimal("0")
        self.annual_unrealized_gains = Decimal("0")
        self.tax_paid_ytd = Decimal("0")
        
        # Daily tracking
        self.daily_tax_history: List[Dict[str, Decimal]] = []
    
    def calculate_progressive_tax(
        self,
        amount: Decimal,
        brackets: List[TaxBracket]
    ) -> Decimal:
        """
        Calculate tax using progressive brackets.
        
        Args:
            amount: Taxable amount
            brackets: List of tax brackets to apply
            
        Returns:
            Total tax owed
        """
        if amount <= 0:
            return Decimal("0")
        
        total_tax = Decimal("0")
        remaining = amount
        
        for bracket in brackets:
            if remaining <= 0:
                break
            
            # Calculate taxable amount in this bracket
            bracket_width = bracket.upper_bound - bracket.lower_bound
            taxable_in_bracket = min(remaining, bracket_width)
            
            # Calculate tax for this bracket
            tax_in_bracket = taxable_in_bracket * bracket.rate
            total_tax += tax_in_bracket
            
            # Reduce remaining amount
            remaining -= taxable_in_bracket
        
        return total_tax
    
    def calculate_daily_tax_liability(
        self,
        daily_income: Decimal,
        realized_gains: Decimal,
        unrealized_gains: Decimal
    ) -> Dict[str, Decimal]:
        """
        Calculate tax liability for a single day.
        
        Args:
            daily_income: Income from salary, bonuses, etc. (TAXABLE)
            realized_gains: Gains from asset sales (TAXABLE)
            unrealized_gains: Market value changes (NOT TAXABLE - tracked only)
        
        Returns:
            Dictionary with detailed tax breakdown
        """
        # Ensure all inputs are Decimal
        daily_income = Decimal(str(daily_income)) if not isinstance(daily_income, Decimal) else daily_income
        realized_gains = Decimal(str(realized_gains)) if not isinstance(realized_gains, Decimal) else realized_gains
        unrealized_gains = Decimal(str(unrealized_gains)) if not isinstance(unrealized_gains, Decimal) else unrealized_gains
        
        # Accumulate for annual tracking
        self.annual_income_accumulated += daily_income
        self.annual_realized_gains += realized_gains
        self.annual_unrealized_gains += unrealized_gains
        
        # Calculate taxes on REALIZED amounts only
        income_tax = self.calculate_progressive_tax(
            daily_income,
            self.income_brackets
        )
        
        capital_gains_tax = self.calculate_progressive_tax(
            realized_gains,
            self.capital_gains_brackets
        )
        
        total_tax = income_tax + capital_gains_tax
        self.tax_paid_ytd += total_tax
        
        # Record daily tax
        tax_record = {
            'income': daily_income,
            'realized_gains': realized_gains,
            'unrealized_gains': unrealized_gains,  # Tracked but NOT taxed
            'income_tax': income_tax,
            'capital_gains_tax': capital_gains_tax,
            'total_tax': total_tax,
            'tax_paid_ytd': self.tax_paid_ytd
        }
        self.daily_tax_history.append(tax_record)
        
        return tax_record
    
    def reset_annual_counters(self) -> None:
        """Reset counters at year boundary (day 365, 730, etc.)."""
        self.annual_income_accumulated = Decimal("0")
        self.annual_realized_gains = Decimal("0")
        self.annual_unrealized_gains = Decimal("0")
        self.tax_paid_ytd = Decimal("0")
    
    def get_effective_tax_rate(self) -> Decimal:
        """
        Calculate effective tax rate for the year.
        
        Returns:
            Effective tax rate as decimal (e.g., 0.15 = 15%)
        """
        total_taxable = self.annual_income_accumulated + self.annual_realized_gains
        
        if total_taxable == 0:
            return Decimal("0")
        
        return self.tax_paid_ytd / total_taxable
    
    def get_annual_summary(self) -> Dict[str, Decimal]:
        """Get summary of annual tax situation."""
        return {
            'annual_income': self.annual_income_accumulated,
            'annual_realized_gains': self.annual_realized_gains,
            'annual_unrealized_gains': self.annual_unrealized_gains,
            'total_tax_paid': self.tax_paid_ytd,
            'effective_tax_rate': self.get_effective_tax_rate()
        }
