"""
Future Wallet - Vibe Calculator
Calculates the financial health "vibe" state for Pet State visualization.
"""

from decimal import Decimal
from typing import Tuple
from simulation_state import SimulationState


class VibeState:
    """Financial health vibe states for Pet State UI."""
    
    THRIVING = "thriving"      # 🌟
    CONTENT = "content"        # 😊
    STABLE = "stable"          # 😌
    STRESSED = "stressed"      # 😰
    PANIC = "panic"            # 😫
    CRITICAL = "critical"      # 🆘


def calculate_vibe(state: SimulationState) -> Tuple[str, str, float]:
    """
    Calculate financial vibe based on current simulation state.
    
    Args:
        state: Current simulation state
        
    Returns:
        Tuple of (vibe_state, emoji, score)
        - vibe_state: One of VibeState constants
        - emoji: Corresponding emoji
        - score: Numerical score 0-100
    """
    # Calculate key metrics
    net_worth = state.get_total_net_worth()
    usd_balance = state.balances.get("USD", Decimal("0"))
    credit_score = state.credit_score.score
    
    # Get recovery slope and shock cluster score
    recovery_slope = state.metrics.recovery_slope
    shock_cluster = state.metrics.shock_cluster_score
    
    # Calculate liquidity ratio (cash / monthly expenses estimate)
    # Assume $2000 monthly expenses as baseline if not tracked
    monthly_expenses = Decimal("2000")
    liquidity_ratio = float(usd_balance / monthly_expenses) if monthly_expenses > 0 else 0
    
    # Calculate vibe score (0-100)
    score = 0.0
    
    # Net worth component (40 points max)
    if net_worth > Decimal("100000"):
        score += 40
    elif net_worth > Decimal("50000"):
        score += 30
    elif net_worth > Decimal("20000"):
        score += 20
    elif net_worth > Decimal("0"):
        score += 10
    else:
        score += 0  # Negative net worth
    
    # Liquidity component (25 points max)
    if liquidity_ratio >= 6:  # 6+ months runway
        score += 25
    elif liquidity_ratio >= 3:  # 3-6 months
        score += 20
    elif liquidity_ratio >= 1:  # 1-3 months
        score += 15
    elif liquidity_ratio >= 0.5:  # 2 weeks
        score += 10
    elif liquidity_ratio >= 0:  # Positive but low
        score += 5
    else:  # Negative balance
        score += 0
    
    # Credit score component (20 points max)
    credit_normalized = float(credit_score - Decimal("300")) / 550  # Normalize 300-850 to 0-1
    score += credit_normalized * 20
    
    # Recovery trend component (10 points max)
    if recovery_slope > Decimal("5"):
        score += 10
    elif recovery_slope > Decimal("0"):
        score += 5
    elif recovery_slope > Decimal("-5"):
        score += 2
    else:
        score += 0
    
    # Shock cluster penalty (5 points max penalty)
    if shock_cluster > Decimal("5"):
        score -= 5
    elif shock_cluster > Decimal("2"):
        score -= 2
    
    # Ensure score is in bounds
    score = max(0, min(100, score))
    
    # Determine vibe state based on score
    if score >= 85:
        return VibeState.THRIVING, "🌟", score
    elif score >= 70:
        return VibeState.CONTENT, "😊", score
    elif score >= 50:
        return VibeState.STABLE, "😌", score
    elif score >= 35:
        return VibeState.STRESSED, "😰", score
    elif score >= 20:
        return VibeState.PANIC, "😫", score
    else:
        return VibeState.CRITICAL, "🆘", score


def get_vibe_color(vibe_state: str) -> str:
    """
    Get the color associated with a vibe state.
    
    Args:
        vibe_state: One of VibeState constants
        
    Returns:
        Hex color code
    """
    colors = {
        VibeState.THRIVING: "#00ff88",   # Bright green
        VibeState.CONTENT: "#88ff44",    # Light green
        VibeState.STABLE: "#ffdd44",     # Yellow
        VibeState.STRESSED: "#ffaa44",   # Orange
        VibeState.PANIC: "#ff6644",      # Red-orange
        VibeState.CRITICAL: "#ff0044",   # Bright red
    }
    return colors.get(vibe_state, "#888888")


def get_vibe_message(vibe_state: str) -> str:
    """
    Get a descriptive message for a vibe state.
    
    Args:
        vibe_state: One of VibeState constants
        
    Returns:
        Human-readable message
    """
    messages = {
        VibeState.THRIVING: "Financial health is excellent! Strong net worth, good liquidity, and positive trends.",
        VibeState.CONTENT: "Finances are in good shape. Comfortable runway and solid credit.",
        VibeState.STABLE: "Financially stable with room for improvement. Monitor spending and savings.",
        VibeState.STRESSED: "Financial pressure detected. Low liquidity or recent shocks. Plan carefully.",
        VibeState.PANIC: "Critical financial stress! Immediate action needed. Consider liquidation or income boost.",
        VibeState.CRITICAL: "Severe financial crisis! Negative balance or depleted reserves. Emergency measures required.",
    }
    return messages.get(vibe_state, "Unknown state")


def get_vibe_recommendation(vibe_state: str) -> str:
    """
    Get actionable recommendations based on vibe state.
    
    Args:
        vibe_state: One of VibeState constants
        
    Returns:
        Recommendation text
    """
    recommendations = {
        VibeState.THRIVING: "Keep up the great work! Consider increasing investments or charitable giving.",
        VibeState.CONTENT: "Maintain current trajectory. Build emergency fund to 6+ months if not already there.",
        VibeState.STABLE: "Focus on building reserves. Reduce discretionary spending and increase savings rate.",
        VibeState.STRESSED: "Urgent: Cut non-essential expenses. Avoid new debt. Look for additional income sources.",
        VibeState.PANIC: "Emergency mode: Liquidate non-essential assets. Negotiate payment plans. Seek financial counseling.",
        VibeState.CRITICAL: "Crisis intervention needed: Contact creditors immediately. Consider bankruptcy consultation if debt is overwhelming.",
    }
    return recommendations.get(vibe_state, "Consult a financial advisor")
