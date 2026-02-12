"""
Future Wallet - Interactive Streamlit Dashboard
Real-time What-If analysis with Pet State visualization.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from decimal import Decimal
from typing import Dict, Any
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation_engine_v2 import SimulationEngine, SimulationInputs, RecurringEvent, EventType
from environmental_engine import GlobalMultiplier
from simulation_state import Asset, AssetType, Liability
from vibe_calculator import calculate_vibe, get_vibe_color, get_vibe_message, get_vibe_recommendation


# Page configuration
st.set_page_config(
    page_title="Future Wallet - Financial Simulator",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Pet State widget
st.markdown("""
<style>
    .pet-state-container {
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        margin: 20px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.5s ease;
    }
    
    .pet-emoji {
        font-size: 120px;
        animation: bounce 2s infinite;
        display: block;
        margin: 20px auto;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-20px); }
    }
    
    .vibe-score {
        font-size: 48px;
        font-weight: bold;
        margin: 15px 0;
    }
    
    .vibe-message {
        font-size: 18px;
        margin: 10px 0;
        opacity: 0.9;
    }
    
    .vibe-recommendation {
        font-size: 16px;
        padding: 15px;
        border-radius: 10px;
        margin-top: 15px;
        background: rgba(255,255,255,0.1);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 10px 0;
    }
    
    .metric-value {
        font-size: 32px;
        font-weight: bold;
    }
    
    .metric-label {
        font-size: 14px;
        opacity: 0.8;
    }
</style>
""", unsafe_allow_html=True)


def create_pet_state_widget(vibe_state: str, emoji: str, score: float, color: str):
    """Create animated Pet State widget."""
    message = get_vibe_message(vibe_state)
    recommendation = get_vibe_recommendation(vibe_state)
    
    html = f"""
    <div class="pet-state-container" style="background: linear-gradient(135deg, {color}20 0%, {color}40 100%);">
        <div class="pet-emoji">{emoji}</div>
        <div class="vibe-score" style="color: {color};">{score:.1f}/100</div>
        <div style="font-size: 24px; font-weight: bold; margin: 10px 0;">{vibe_state.upper()}</div>
        <div class="vibe-message">{message}</div>
        <div class="vibe-recommendation">{recommendation}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def create_default_inputs() -> SimulationInputs:
    """Create default simulation inputs."""
    return SimulationInputs(
        initial_balances={"USD": Decimal("10000.00")},
        initial_assets=[
            Asset("Emergency_Fund", AssetType.LIQUID, Decimal("5000.00")),
            Asset("Index_Fund", AssetType.YIELD_GENERATING, Decimal("20000.00"))
        ],
        recurring_income=[
            RecurringEvent(EventType.INCOME, Decimal("5000.00"), 30, description="Monthly Salary")
        ],
        recurring_expenses=[
            RecurringEvent(EventType.EXPENSE, Decimal("1500.00"), 30, description="Rent"),
            RecurringEvent(EventType.EXPENSE, Decimal("500.00"), 30, description="Groceries"),
            RecurringEvent(EventType.EXPENSE, Decimal("200.00"), 30, description="Utilities"),
            RecurringEvent(EventType.EXPENSE, Decimal("300.00"), 30, description="Transportation")
        ],
        initial_liabilities=[
            Liability("Student_Loan", Decimal("25000.00"), Decimal("0.05"), 
                     Decimal("200.00"), 30, description="Student loan payment")
        ]
    )


def run_simulation_with_multipliers(
    inputs: SimulationInputs,
    days: int,
    seed: int,
    income_mult: float,
    expense_mult: float,
    tax_mult: float,
    yield_mult: float
) -> SimulationEngine:
    """Run simulation with custom global multipliers."""
    engine = SimulationEngine(
        seed=seed,
        inputs=inputs,
        horizon_days=days,
        enable_environmental_events=True
    )
    
    # Create custom multiplier
    custom_multiplier = GlobalMultiplier(
        income_multiplier=Decimal(str(income_mult)),
        expense_multiplier=Decimal(str(expense_mult)),
        tax_multiplier=Decimal(str(tax_mult)),
        yield_multiplier=Decimal(str(yield_mult))
    )
    
    # Override environmental multipliers
    if engine.environmental_engine:
        engine.environmental_engine.current_multipliers = custom_multiplier
    
    # Run simulation
    engine.run_simulation(snapshot_frequency=30)
    
    return engine


def plot_net_worth_timeline(engine: SimulationEngine):
    """Create Plotly chart for net worth over time."""
    # Extract daily data
    days = []
    net_worths = []
    
    for day in range(engine.current_day + 1):
        days.append(day)
        net_worths.append(float(engine.state.get_total_net_worth()))
        if day < engine.current_day:
            engine.state.advance_day()
    
    # Create figure
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=days,
        y=net_worths,
        mode='lines',
        name='Net Worth',
        line=dict(color='#667eea', width=3),
        fill='tonexty',
        fillcolor='rgba(102, 126, 234, 0.2)'
    ))
    
    fig.update_layout(
        title="Net Worth Over Time",
        xaxis_title="Day",
        yaxis_title="Net Worth (USD)",
        template="plotly_dark",
        height=400,
        hovermode='x unified'
    )
    
    return fig


def plot_credit_score_timeline(engine: SimulationEngine):
    """Create Plotly chart for credit score over time."""
    days = list(range(engine.current_day + 1))
    # For now, use current credit score (would need to track history for real timeline)
    credit_scores = [float(engine.state.credit_score.score)] * len(days)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=days,
        y=credit_scores,
        mode='lines',
        name='Credit Score',
        line=dict(color='#f093fb', width=3)
    ))
    
    # Add credit score ranges
    fig.add_hrect(y0=300, y1=579, fillcolor="red", opacity=0.1, line_width=0, annotation_text="Poor")
    fig.add_hrect(y0=580, y1=669, fillcolor="orange", opacity=0.1, line_width=0, annotation_text="Fair")
    fig.add_hrect(y0=670, y1=739, fillcolor="yellow", opacity=0.1, line_width=0, annotation_text="Good")
    fig.add_hrect(y0=740, y1=799, fillcolor="lightgreen", opacity=0.1, line_width=0, annotation_text="Very Good")
    fig.add_hrect(y0=800, y1=850, fillcolor="green", opacity=0.1, line_width=0, annotation_text="Excellent")
    
    fig.update_layout(
        title="Credit Score Tracking",
        xaxis_title="Day",
        yaxis_title="Credit Score",
        yaxis_range=[300, 850],
        template="plotly_dark",
        height=400,
        hovermode='x unified'
    )
    
    return fig


def plot_asset_breakdown(engine: SimulationEngine):
    """Create Plotly pie chart for asset allocation."""
    assets = engine.state.assets
    
    if not assets:
        # No assets to display
        fig = go.Figure()
        fig.add_annotation(text="No assets in portfolio", showarrow=False)
        fig.update_layout(template="plotly_dark", height=400)
        return fig
    
    labels = []
    values = []
    colors = []
    
    color_map = {
        AssetType.LIQUID: '#4CAF50',
        AssetType.ILLIQUID: '#FF9800',
        AssetType.YIELD_GENERATING: '#2196F3'
    }
    
    for name, asset in assets.items():
        labels.append(name)
        values.append(float(asset.value))
        colors.append(color_map.get(asset.asset_type, '#9E9E9E'))
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        hole=0.4
    )])
    
    fig.update_layout(
        title="Asset Allocation",
        template="plotly_dark",
        height=400
    )
    
    return fig


def main():
    """Main Streamlit application."""
    
    # Title
    st.title("💰 Future Wallet - Interactive Financial Simulator")
    st.markdown("### Real-time What-If Analysis with Pet State Visualization")
    st.markdown("---")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("⚙️ Simulation Controls")
        
        # Simulation parameters
        st.subheader("Basic Parameters")
        sim_days = st.slider("Simulation Days", 30, 730, 365, 30)
        seed = st.number_input("Random Seed", value=42, min_value=1)
        
        st.markdown("---")
        
        # What-If sliders
        st.subheader("🎛️ What-If Analysis")
        st.markdown("*Move sliders to see instant impact*")
        
        income_mult = st.slider(
            "Income Multiplier",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05,
            help="1.0 = normal, >1.0 = raise, <1.0 = pay cut"
        )
        
        expense_mult = st.slider(
            "Expense Multiplier",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05,
            help="1.0 = normal, >1.0 = inflation, <1.0 = frugal living"
        )
        
        tax_mult = st.slider(
            "Tax Multiplier",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05,
            help="1.0 = normal, >1.0 = higher taxes, <1.0 = tax breaks"
        )
        
        yield_mult = st.slider(
            "Yield Multiplier",
            min_value=0.5,
            max_value=2.0,
            value=1.0,
            step=0.05,
            help="1.0 = normal, >1.0 = bull market, <1.0 = bear market"
        )
        
        st.markdown("---")
        
        # Run button
        run_sim = st.button("🚀 Run Simulation", type="primary", use_container_width=True)
    
    # Initialize session state
    if 'engine' not in st.session_state or run_sim:
        with st.spinner('Running simulation...'):
            inputs = create_default_inputs()
            st.session_state.engine = run_simulation_with_multipliers(
                inputs, sim_days, seed,
                income_mult, expense_mult, tax_mult, yield_mult
            )
    
    engine = st.session_state.engine
    state = engine.get_state()
    
    # Calculate vibe
    vibe_state, emoji, score = calculate_vibe(state)
    color = get_vibe_color(vibe_state)
    
    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Net Worth",
            f"${state.get_total_net_worth():,.2f}",
            help="Total assets minus liabilities"
        )
    
    with col2:
        st.metric(
            "Cash Balance",
            f"${state.balances.get('USD', Decimal('0')):,.2f}",
            help="Available liquid cash"
        )
    
    with col3:
        st.metric(
            "Credit Score",
            f"{state.credit_score.score}",
            help="Current credit score (300-850)"
        )
    
    with col4:
        st.metric(
            "Total Assets",
            f"${sum(float(a.value) for a in state.assets.values()):,.2f}",
            help="Sum of all asset values"
        )
    
    st.markdown("---")
    
    # Pet State Widget (centered)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        create_pet_state_widget(vibe_state, emoji, score, color)
    
    st.markdown("---")
    
    # Charts section
    st.subheader("📊 Financial Analysis")
    
    tab1, tab2, tab3 = st.tabs(["Net Worth Timeline", "Credit Score", "Asset Allocation"])
    
    with tab1:
        st.plotly_chart(plot_net_worth_timeline(engine), use_container_width=True)
    
    with tab2:
        st.plotly_chart(plot_credit_score_timeline(engine), use_container_width=True)
    
    with tab3:
        st.plotly_chart(plot_asset_breakdown(engine), use_container_width=True)
    
    st.markdown("---")
    
    # Detailed state information
    with st.expander("📋 Detailed Financial State"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Assets")
            if state.assets:
                for name, asset in state.assets.items():
                    st.write(f"**{name}**: ${asset.value:,.2f} ({asset.asset_type.value})")
            else:
                st.write("No assets")
        
        with col2:
            st.subheader("Liabilities")
            if state.liabilities:
                for name, liability in state.liabilities.items():
                    st.write(f"**{name}**: ${liability.principal:,.2f} @ {liability.interest_rate*100:.2f}%")
            else:
                st.write("No liabilities")
        
        st.subheader("Metrics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Recovery Slope", f"{state.metrics.recovery_slope:.2f}")
        with col2:
            st.metric("Shock Cluster Score", f"{state.metrics.shock_cluster_score:.2f}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; opacity: 0.7;'>
        <p>Future Wallet v1.0.0 | Built for DATAFEST'26 | 
        <a href='https://github.com/AfrazAhmad11/future-wallet' target='_blank'>GitHub</a></p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
