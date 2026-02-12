"""
Future Wallet - Credit Score Module
Dynamic credit scoring based on debt management, payment punctuality, and restructuring.
Formula: CS(t+1) = f(Debt Ratio, Punctuality, Restructuring)
"""

from decimal import Decimal
from typing import List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class CreditScoreMetrics:
    """
    Tracks credit score components and history.
    
    Credit Score Formula:
    CS(t+1) = CS(t) + α·DR_impact + β·P_impact + γ·R_impact
    
    Where:
    - DR_impact = -100 * (debt_ratio - 0.3) if debt_ratio > 0.3 else 0
    - P_impact = +5 if payment_success else -20
    - R_impact = -50 * restructuring_delta
    - α=1.0, β=1.0, γ=1.0 (weights)
    
    Score Range: [300, 850] (FICO-style)
    """
    
    current_score: Decimal = Decimal("750")  # Starting score (good credit)
    score_history: List[Decimal] = field(default_factory=list)
    
    # Component tracking
    debt_ratio_history: List[Decimal] = field(default_factory=list)
    punctuality_history: List[bool] = field(default_factory=list)
    restructuring_count: int = 0
    
    # Weights for formula components
    ALPHA: Decimal = Decimal("1.0")  # Debt ratio weight
    BETA: Decimal = Decimal("1.0")   # Punctuality weight
    GAMMA: Decimal = Decimal("1.0")  # Restructuring weight
    
    # Constants
    DEBT_RATIO_THRESHOLD: Decimal = Decimal("0.3")  # 30% debt-to-assets
    PUNCTUALITY_BONUS: Decimal = Decimal("5")
    PUNCTUALITY_PENALTY: Decimal = Decimal("-20")
    RESTRUCTURING_PENALTY: Decimal = Decimal("-50")
    
    MIN_SCORE: Decimal = Decimal("300")
    MAX_SCORE: Decimal = Decimal("850")
    
    def calculate_next_score(
        self,
        debt_ratio: Decimal,
        payment_success: bool,
        restructuring_delta: int = 0
    ) -> Decimal:
        """
        Calculate CS(t+1) based on current financial behavior.
        
        Args:
            debt_ratio: Total liabilities / Total assets (as decimal, e.g., 0.25 = 25%)
            payment_success: True if all liability payments made on time
            restructuring_delta: Number of new restructuring events (usually 0 or 1)
            
        Returns:
            New credit score (bounded to [300, 850])
        """
        # Ensure debt_ratio is Decimal
        if not isinstance(debt_ratio, Decimal):
            debt_ratio = Decimal(str(debt_ratio))
        
        # Record history
        self.debt_ratio_history.append(debt_ratio)
        self.punctuality_history.append(payment_success)
        self.restructuring_count += restructuring_delta
        
        # Calculate impact components
        
        # 1. Debt Ratio Impact (negative if above threshold)
        if debt_ratio > self.DEBT_RATIO_THRESHOLD:
            dr_impact = -Decimal("100") * (debt_ratio - self.DEBT_RATIO_THRESHOLD)
        else:
            dr_impact = Decimal("0")
        
        # 2. Punctuality Impact
        p_impact = self.PUNCTUALITY_BONUS if payment_success else self.PUNCTUALITY_PENALTY
        
        # 3. Restructuring Impact
        r_impact = self.RESTRUCTURING_PENALTY * Decimal(str(restructuring_delta))
        
        # Apply weighted formula
        total_impact = (
            self.ALPHA * dr_impact +
            self.BETA * p_impact +
            self.GAMMA * r_impact
        )
        
        # Update score with bounds
        new_score = self.current_score + total_impact
        new_score = max(self.MIN_SCORE, min(self.MAX_SCORE, new_score))
        
        self.current_score = new_score
        self.score_history.append(new_score)
        
        return new_score
    
    def get_score_rating(self) -> str:
        """
        Get qualitative rating for current score.
        
        Returns:
            Rating string (Excellent, Good, Fair, Poor, Very Poor)
        """
        score = self.current_score
        
        if score >= Decimal("800"):
            return "Excellent"
        elif score >= Decimal("740"):
            return "Very Good"
        elif score >= Decimal("670"):
            return "Good"
        elif score >= Decimal("580"):
            return "Fair"
        elif score >= Decimal("500"):
            return "Poor"
        else:
            return "Very Poor"
    
    def get_component_breakdown(self) -> Dict[str, Any]:
        """Get detailed breakdown of score components."""
        if not self.debt_ratio_history:
            return {
                'current_score': str(self.current_score),
                'rating': self.get_score_rating(),
                'debt_ratio': 'N/A',
                'punctuality_rate': 'N/A',
                'restructuring_count': self.restructuring_count
            }
        
        # Calculate punctuality rate
        if self.punctuality_history:
            punctuality_rate = sum(self.punctuality_history) / len(self.punctuality_history)
        else:
            punctuality_rate = 1.0
        
        return {
            'current_score': str(self.current_score),
            'rating': self.get_score_rating(),
            'latest_debt_ratio': str(self.debt_ratio_history[-1]),
            'punctuality_rate': f"{punctuality_rate:.1%}",
            'restructuring_count': self.restructuring_count,
            'score_trend': self._calculate_trend()
        }
    
    def _calculate_trend(self) -> str:
        """Calculate score trend (improving, declining, stable)."""
        if len(self.score_history) < 2:
            return "Stable"
        
        recent_change = self.score_history[-1] - self.score_history[-2]
        
        if recent_change > Decimal("10"):
            return "Improving"
        elif recent_change < Decimal("-10"):
            return "Declining"
        else:
            return "Stable"
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize metrics to dictionary."""
        return {
            'current_score': str(self.current_score),
            'score_history': [str(s) for s in self.score_history],
            'debt_ratio_history': [str(d) for d in self.debt_ratio_history],
            'punctuality_history': self.punctuality_history,
            'restructuring_count': self.restructuring_count
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CreditScoreMetrics":
        """Deserialize metrics from dictionary."""
        return cls(
            current_score=Decimal(data['current_score']),
            score_history=[Decimal(s) for s in data['score_history']],
            debt_ratio_history=[Decimal(d) for d in data['debt_ratio_history']],
            punctuality_history=data['punctuality_history'],
            restructuring_count=data['restructuring_count']
        )


def calculate_debt_ratio(total_liabilities: Decimal, total_assets: Decimal) -> Decimal:
    """
    Calculate debt-to-asset ratio.
    
    Args:
        total_liabilities: Sum of all outstanding debts
        total_assets: Sum of all asset values
        
    Returns:
        Debt ratio as decimal (e.g., 0.25 = 25%)
    """
    if total_assets <= 0:
        # Edge case: no assets means infinite debt ratio
        # Cap at 1.0 (100%) for practical purposes
        return Decimal("1.0")
    
    ratio = total_liabilities / total_assets
    return min(ratio, Decimal("1.0"))  # Cap at 100%
