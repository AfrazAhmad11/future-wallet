"""
Future Wallet - Vibe Calculator
Calculates Financial Vibe score (0-100) and Pet State from Phase 1 metrics.
Formula: Vibe = 30% × Shock_Score + 40% × Liquidity_Score + 30% × Recovery_Score
"""

from decimal import Decimal
from typing import Dict, List
from enum import Enum

from simulation_state import SimulationState, AssetType


class PetState(Enum):
    """Pet emotional states based on financial health."""
    THRIVING = "thriving"      # 85-100: Excellent financial health 🌟
    HAPPY = "happy"            # 70-84: Good financial health 😊
    CONTENT = "content"        # 55-69: Stable financial health 😌
    ANXIOUS = "anxious"        # 40-54: Concerning financial health 😰
    STRESSED = "stressed"      # 25-39: Poor financial health 😫
    CRITICAL = "critical"      # 0-24: Crisis financial health 🆘


class VibeCalculator:
    """
    Calculates Financial Vibe score and Pet State.
    
    Formula:
    Vibe = 30% × Shock_Score + 40% × Liquidity_Score + 30% × Recovery_Score
    
    Where:
    - Shock_Score: Inverse of shock clustering (fewer shocks = higher score)
    - Liquidity_Score: Ratio of liquid assets to total net worth
    - Recovery_Score: Normalized recovery slope (positive recovery = higher score)
    """
    
    # Component weights (must sum to 1.0)
    WEIGHT_SHOCK_CLUSTERING = Decimal("0.30")
    WEIGHT_LIQUIDITY = Decimal("0.40")
    WEIGHT_RECOVERY_SLOPE = Decimal("0.30")
    
    # Normalization parameters
    MAX_SHOCK_CLUSTERING = Decimal("0.1")  # 10% of days with shocks = very volatile
    MAX_RECOVERY_SLOPE = Decimal("100")    # Reasonable daily recovery range: [-100, +100]
    
    def __init__(self):
        """Initialize vibe calculator."""
        self.vibe_history: List[Decimal] = []
        self.pet_state_history: List[PetState] = []
    
    def calculate_vibe_score(self, state: SimulationState) -> Decimal:
        """
        Calculate Financial Vibe score (0-100).
        
        Args:
            state: Current simulation state
            
        Returns:
            Vibe score in range [0, 100]
        """
        # Component 1: Shock Clustering Score (inverse - fewer shocks = higher score)
        shock_score = self._calculate_shock_score(state)
        
        # Component 2: Liquidity Ratio Score
        liquidity_score = self._calculate_liquidity_score(state)
        
        # Component 3: Recovery Slope Score
        recovery_score = self._calculate_recovery_score(state)
        
        # Weighted combination
        vibe_score = (
            self.WEIGHT_SHOCK_CLUSTERING * shock_score +
            self.WEIGHT_LIQUIDITY * liquidity_score +
            self.WEIGHT_RECOVERY_SLOPE * recovery_score
        )
        
        # Ensure bounds [0, 100]
        vibe_score = max(Decimal("0"), min(Decimal("100"), vibe_score))
        
        self.vibe_history.append(vibe_score)
        return vibe_score
    
    def _calculate_shock_score(self, state: SimulationState) -> Decimal:
        """
        Calculate shock clustering component score.
        
        Logic: Fewer shocks = higher score
        - 0 shocks = 100 points
        - Max clustering (10% of days) = 0 points
        """
        shock_cluster_raw = state.shock_clustering.get_cluster_score()
        
        # Normalize: inverse relationship
        if shock_cluster_raw >= self.MAX_SHOCK_CLUSTERING:
            return Decimal("0")
        
        shock_score = Decimal("100") * (Decimal("1") - (shock_cluster_raw / self.MAX_SHOCK_CLUSTERING))
        return max(Decimal("0"), min(Decimal("100"), shock_score))
    
    def _calculate_liquidity_score(self, state: SimulationState) -> Decimal:
        """
        Calculate liquidity ratio component score.
        
        Logic: Higher liquidity = higher score
        - 100% liquid = 100 points
        - 0% liquid = 0 points
        """
        liquidity_ratio = self._calculate_liquidity_ratio(state)
        
        # Direct mapping: liquidity ratio to score
        liquidity_score = liquidity_ratio * Decimal("100")
        return min(Decimal("100"), liquidity_score)
    
    def _calculate_recovery_score(self, state: SimulationState) -> Decimal:
        """
        Calculate recovery slope component score.
        
        Logic: Positive recovery = higher score
        - Max positive slope (+100/day) = 100 points
        - Zero slope = 50 points
        - Max negative slope (-100/day) = 0 points
        """
        recovery_slope = state.recovery_metrics.get_slope()
        
        # Normalize to [0, 100] range
        # Assume slope range of [-100, +100]
        normalized = (recovery_slope + self.MAX_RECOVERY_SLOPE) / (Decimal("2") * self.MAX_RECOVERY_SLOPE)
        recovery_score = normalized * Decimal("100")
        
        return max(Decimal("0"), min(Decimal("100"), recovery_score))
    
    def _calculate_liquidity_ratio(self, state: SimulationState) -> Decimal:
        """
        Calculate ratio of liquid assets to total net worth.
        
        Returns:
            Liquidity ratio in range [0, 1]
        """
        total_net_worth = state.get_total_net_worth()
        
        if total_net_worth <= 0:
            return Decimal("0")  # Edge case: negative or zero net worth
        
        # Liquid assets = cash + liquid asset types
        liquid_value = state.get_balance("USD")  # Cash balance
        
        for asset in state.assets.values():
            if asset.asset_type == AssetType.LIQUID:
                liquid_value += asset.value
        
        liquidity_ratio = liquid_value / total_net_worth
        return min(Decimal("1"), liquidity_ratio)  # Cap at 100%
    
    def get_pet_state(self, vibe_score: Decimal) -> PetState:
        """
        Map vibe score to pet emotional state.
        
        Args:
            vibe_score: Financial vibe score (0-100)
            
        Returns:
            PetState enum value
        """
        if vibe_score >= Decimal("85"):
            pet_state = PetState.THRIVING
        elif vibe_score >= Decimal("70"):
            pet_state = PetState.HAPPY
        elif vibe_score >= Decimal("55"):
            pet_state = PetState.CONTENT
        elif vibe_score >= Decimal("40"):
            pet_state = PetState.ANXIOUS
        elif vibe_score >= Decimal("25"):
            pet_state = PetState.STRESSED
        else:
            pet_state = PetState.CRITICAL
        
        self.pet_state_history.append(pet_state)
        return pet_state
    
    def get_pet_message(self, pet_state: PetState) -> str:
        """Get friendly message for pet state."""
        messages = {
            PetState.THRIVING: "🌟 Your pet is dancing with joy! Financial health is excellent!",
            PetState.HAPPY: "😊 Your pet is wagging its tail happily. Things are looking good!",
            PetState.CONTENT: "😌 Your pet is relaxed and comfortable. Finances are stable.",
            PetState.ANXIOUS: "😰 Your pet looks worried... Financial health needs attention.",
            PetState.STRESSED: "😫 Your pet is pacing nervously. Financial situation is concerning.",
            PetState.CRITICAL: "🆘 Your pet needs immediate help! Financial crisis detected!"
        }
        return messages[pet_state]
    
    def get_component_breakdown(self, state: SimulationState) -> Dict[str, Decimal]:
        """
        Get detailed breakdown of vibe score components.
        
        Args:
            state: Current simulation state
            
        Returns:
            Dictionary with component scores and raw metrics
        """
        shock_cluster_raw = state.shock_clustering.get_cluster_score()
        liquidity_ratio = self._calculate_liquidity_ratio(state)
        recovery_slope = state.recovery_metrics.get_slope()
        
        shock_score = self._calculate_shock_score(state)
        liquidity_score = self._calculate_liquidity_score(state)
        recovery_score = self._calculate_recovery_score(state)
        
        vibe_score = self.calculate_vibe_score(state)
        
        return {
            # Raw metrics
            'shock_clustering_raw': shock_cluster_raw,
            'liquidity_ratio': liquidity_ratio,
            'recovery_slope': recovery_slope,
            
            # Component scores
            'shock_score': shock_score,
            'liquidity_score': liquidity_score,
            'recovery_score': recovery_score,
            
            # Final score
            'vibe_score': vibe_score
        }
    
    def to_dict(self) -> Dict[str, any]:
        """Serialize calculator state to dictionary."""
        return {
            'vibe_history': [str(v) for v in self.vibe_history],
            'pet_state_history': [ps.value for ps in self.pet_state_history]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, any]) -> "VibeCalculator":
        """Deserialize calculator from dictionary."""
        calc = cls()
        calc.vibe_history = [Decimal(v) for v in data['vibe_history']]
        calc.pet_state_history = [PetState(ps) for ps in data['pet_state_history']]
        return calc
