"""
Future Wallet - Streamlit Interactive Dashboard
A comprehensive web-based GUI for the Future Wallet simulation engine.
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from decimal import Decimal
from datetime import datetime
from typing import Dict, List, Any
from io import BytesIO

# Import Future Wallet components
from simulation_state import SimulationState, Asset, AssetType
from simulation_engine import SimulationEngine, SimulationInputs, RecurringEvent, FinancialEvent, Liability, EventType
from dag_executor import DAGExecutor
from tax_calculator import TaxCalculator
from credit_score_module import CreditScoreMetrics, calculate_debt_ratio
from vibe_calculator import VibeCalculator, PetState

# PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
    from reportlab.lib import colors
    import matplotlib.pyplot as plt
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# Page configuration
st.set_page_config(
    page_title="Future Wallet Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #2E86AB, #A23B72);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def get_pet_config(pet_state: PetState) -> Dict:
    """Get visual configuration for pet state."""
    configs = {
        PetState.THRIVING: {
            "emoji": "🌟",
            "color": "#00C853",
            "message": "Your pet is dancing with joy!",
            "animation": "bounce"
        },
        PetState.HAPPY: {
            "emoji": "😊",
            "color": "#64DD17",
            "message": "Your pet is wagging its tail happily!",
            "animation": "pulse"
        },
        PetState.CONTENT: {
            "emoji": "😌",
            "color": "#FFD600",
            "message": "Your pet is relaxed and comfortable.",
            "animation": "none"
        },
        PetState.ANXIOUS: {
            "emoji": "😰",
            "color": "#FF6F00",
            "message": "Your pet looks worried...",
            "animation": "shake"
        },
        PetState.STRESSED: {
            "emoji": "😫",
            "color": "#DD2C00",
            "message": "Your pet is pacing nervously!",
            "animation": "shake-intense"
        },
        PetState.CRITICAL: {
            "emoji": "🆘",
            "color": "#B71C1C",
            "message": "Your pet needs immediate help!",
            "animation": "flash"
        }
    }
    return configs.get(pet_state, configs[PetState.CONTENT])


def get_event_icon(event_type: EventType) -> str:
    """Get icon for event type."""
    icons = {
        EventType.INCOME: "💵",
        EventType.EXPENSE: "💸",
        EventType.YIELD_DISTRIBUTION: "📈",
        EventType.LIABILITY_PAYMENT: "🏦",
        EventType.ASSET_PURCHASE: "🛒",
        EventType.ASSET_SALE: "💰"
    }
    return icons.get(event_type, "📋")


def get_event_color(event_type: EventType) -> str:
    """Get color for event type."""
    colors = {
        EventType.INCOME: "#00C853",
        EventType.EXPENSE: "#DD2C00",
        EventType.YIELD_DISTRIBUTION: "#2E86AB",
        EventType.LIABILITY_PAYMENT: "#FF6F00",
        EventType.ASSET_PURCHASE: "#A23B72",
        EventType.ASSET_SALE: "#FFD600"
    }
    return colors.get(event_type, "#666666")


@st.cache_data(ttl=3600)
def run_simulation(
    seed: int,
    horizon_years: int,
    initial_balance: float,
    monthly_income: float,
    monthly_expenses: float,
    monthly_debt: float,
    debt_principal: float,
    assets: List[Dict],
    inflation_rate: float,
    tax_multiplier: float,
    yield_multiplier: float
) -> Dict:
    """Run the simulation with given parameters."""
    
    horizon_days = horizon_years * 365
    
    # Create initial state
    initial_balances = {"USD": Decimal(str(initial_balance))}
    
    initial_assets = []
    for asset_data in assets:
        initial_assets.append(Asset(
            name=asset_data["name"],
            asset_type=AssetType[asset_data["type"]],
            value=Decimal(str(asset_data["value"])),
            currency="USD"
        ))
    
    # Create recurring events
    recurring_income = [
        RecurringEvent(
            event_type=EventType.INCOME,
            amount=Decimal(str(monthly_income)),
            frequency_days=30,
            start_day=0,
            description="Monthly Salary",
            currency="USD"
        )
    ]
    
    recurring_expenses = [
        RecurringEvent(
            event_type=EventType.EXPENSE,
            amount=Decimal(str(monthly_expenses)),
            frequency_days=30,
            start_day=0,
            description="Monthly Expenses",
            currency="USD"
        )
    ]
    
    # Create liabilities
    liabilities = []
    if debt_principal > 0:
        liabilities.append(
            Liability(
                name="Debt",
                principal=Decimal(str(debt_principal)),
                interest_rate=Decimal("0.05"),
                payment_amount=Decimal(str(monthly_debt)),
                payment_frequency_days=30,
                start_day=0,
                currency="USD"
            )
        )
    
    # Create yield events with multiplier
    one_time_events = []
    for asset_data in assets:
        if asset_data["type"] == "YIELD_GENERATING":
            daily_yield = Decimal(str(asset_data["value"])) * Decimal("0.00019") * Decimal(str(yield_multiplier))
            for day in range(horizon_days + 1):
                one_time_events.append(
                    FinancialEvent(
                        day=day,
                        event_type=EventType.YIELD_DISTRIBUTION,
                        amount=daily_yield,
                        currency="USD",
                        description=f"{asset_data['name']} Yield"
                    )
                )
    
    # Create simulation inputs
    inputs = SimulationInputs(
        initial_balances=initial_balances,
        initial_assets=initial_assets,
        recurring_income=recurring_income,
        recurring_expenses=recurring_expenses,
        one_time_events=one_time_events,
        liabilities=liabilities
    )
    
    # Run simulation
    state = SimulationState(seed, inputs.initial_balances, inputs.initial_assets)
    tax_calc = TaxCalculator()
    
    # Apply tax multiplier
    if tax_multiplier != 1.0:
        for bracket in tax_calc.income_brackets:
            bracket.rate *= Decimal(str(tax_multiplier))
        for bracket in tax_calc.capital_gains_brackets:
            bracket.rate *= Decimal(str(tax_multiplier))
    
    dag = DAGExecutor(state, tax_calc)
    credit = CreditScoreMetrics()
    vibe = VibeCalculator()
    
    engine = SimulationEngine(seed, inputs, horizon_days)
    
    # Track metrics
    days = []
    net_worth_values = []
    credit_scores = []
    vibe_scores = []
    pet_states = []
    cash_balances = []
    events_log = []
    
    initial_net_worth = state.get_total_net_worth()
    
    for day in range(horizon_days + 1):
        events = engine._get_events_for_day(day)
        dag.execute_daily_cycle(day, events)
        
        # Update credit score
        total_liabilities = sum(lib.principal for lib in liabilities)
        debt_ratio = calculate_debt_ratio(total_liabilities, state.get_total_net_worth())
        payment_success = state.get_balance("USD") >= 0
        credit.calculate_next_score(debt_ratio, payment_success, 0)
        
        # Update vibe
        vibe_score = vibe.calculate_vibe_score(state)
        pet_state = vibe.get_pet_state(vibe_score)
        
        # Record daily metrics
        if day % 7 == 0:  # Weekly sampling
            days.append(day)
            net_worth_values.append(float(state.get_total_net_worth()))
            credit_scores.append(float(credit.current_score))
            vibe_scores.append(float(vibe_score))
            pet_states.append(pet_state.value)
            cash_balances.append(float(state.get_balance("USD")))
        
        # Log events
        for event in events:
            events_log.append({
                "day": day,
                "type": event.event_type.value,
                "description": event.description,
                "amount": float(event.amount)
            })
        
        state.advance_day()
    
    final_net_worth = state.get_total_net_worth()
    net_worth_change = ((final_net_worth - initial_net_worth) / initial_net_worth * 100) if initial_net_worth > 0 else 0
    
    return {
        "seed": seed,
        "horizon_days": horizon_days,
        "days": days,
        "net_worth_values": net_worth_values,
        "credit_scores": credit_scores,
        "vibe_scores": vibe_scores,
        "pet_states": pet_states,
        "cash_balances": cash_balances,
        "events": events_log,
        "initial_net_worth": float(initial_net_worth),
        "final_net_worth": float(final_net_worth),
        "net_worth_change": float(net_worth_change),
        "final_credit_score": credit_scores[-1] if credit_scores else 650,
        "final_vibe_score": vibe_scores[-1] if vibe_scores else 50,
        "final_pet_state": pet_states[-1] if pet_states else "content"
    }


def generate_pdf_report(results: Dict) -> bytes:
    """Generate PDF report of simulation results."""
    if not PDF_AVAILABLE:
        return b"PDF generation requires reportlab. Install with: pip install reportlab"
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2E86AB'),
        spaceAfter=20,
        alignment=1  # Center
    )
    
    story.append(Paragraph("Future Wallet Simulation Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Summary table
    summary_data = [
        ['Metric', 'Value'],
        ['Simulation Period', f"{results['horizon_days']} days ({results['horizon_days']//365} years)"],
        ['Random Seed', str(results['seed'])],
        ['Initial Net Worth', f"${results['initial_net_worth']:,.2f}"],
        ['Final Net Worth', f"${results['final_net_worth']:,.2f}"],
        ['Net Worth Change', f"{results['net_worth_change']:+.2f}%"],
        ['Final Credit Score', f"{results['final_credit_score']:.0f}"],
        ['Final Vibe Score', f"{results['final_vibe_score']:.1f}/100"],
        ['Final Pet State', results['final_pet_state'].upper()],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9)
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Charts
    story.append(Paragraph("Performance Charts", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    # Net Worth Chart
    fig, ax = plt.subplots(figsize=(6, 2.5))
    ax.plot(results['days'], results['net_worth_values'], color='#2E86AB', linewidth=2)
    ax.set_xlabel('Day', fontsize=9)
    ax.set_ylabel('Net Worth ($)', fontsize=9)
    ax.set_title('Net Worth Over Time', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.tick_params(labelsize=8)
    
    chart_buffer = BytesIO()
    plt.savefig(chart_buffer, format='png', dpi=150, bbox_inches='tight')
    chart_buffer.seek(0)
    plt.close()
    
    story.append(Image(chart_buffer, width=6*inch, height=2.5*inch))
    story.append(Spacer(1, 0.2*inch))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


# ============================================================================
# MAIN DASHBOARD
# ============================================================================

# Header
st.markdown('<h1 class="main-header">💰 Future Wallet Dashboard</h1>', unsafe_allow_html=True)

# ============================================================================
# LEFT SIDEBAR: Inputs
# ============================================================================

st.sidebar.header("⚙️ Simulation Configuration")

# Initial balance
initial_balance = st.sidebar.number_input(
    "💵 Starting Cash (USD)",
    min_value=0.0,
    value=20000.0,
    step=1000.0,
    format="%.2f"
)

# Assets
st.sidebar.subheader("📊 Initial Assets")
num_assets = st.sidebar.number_input("Number of Assets", 1, 5, 2, key="num_assets")

assets = []
for i in range(num_assets):
    with st.sidebar.expander(f"Asset {i+1}", expanded=(i == 0)):
        name = st.text_input("Name", f"Asset {i+1}", key=f"asset_name_{i}")
        asset_type = st.selectbox(
            "Type",
            ["LIQUID", "YIELD_GENERATING", "ILLIQUID"],
            index=1 if i == 0 else 0,
            key=f"asset_type_{i}"
        )
        value = st.number_input(
            "Value ($)",
            min_value=0.0,
            value=100000.0 if i == 0 else 50000.0,
            step=1000.0,
            key=f"asset_value_{i}"
        )
        assets.append({"name": name, "type": asset_type, "value": value})

# Recurring events
st.sidebar.subheader("📅 Monthly Cash Flow")

monthly_income = st.sidebar.number_input(
    "💰 Income",
    min_value=0.0,
    value=6000.0,
    step=100.0
)

monthly_expenses = st.sidebar.number_input(
    "💸 Expenses",
    min_value=0.0,
    value=3300.0,
    step=100.0
)

monthly_debt = st.sidebar.number_input(
    "🏦 Debt Payment",
    min_value=0.0,
    value=1200.0,
    step=50.0
)

debt_principal = st.sidebar.number_input(
    "📊 Total Debt Principal",
    min_value=0.0,
    value=200000.0,
    step=1000.0
)

# Simulation settings
st.sidebar.subheader("🎯 Simulation Settings")

horizon_years = st.sidebar.slider(
    "Horizon (Years)",
    min_value=1,
    max_value=10,
    value=3
)

seed = st.sidebar.number_input(
    "Random Seed",
    min_value=0,
    value=42,
    step=1
)

# Run button
run_button = st.sidebar.button("🚀 Run Simulation", type="primary", use_container_width=True)

# ============================================================================
# CENTER: Main Charts & What-If Analysis
# ============================================================================

# What-If Sliders (always visible)
st.subheader("🎛️ What-If Analysis")

col1, col2, col3 = st.columns(3)

with col1:
    inflation_rate = st.slider(
        "📈 Inflation Rate",
        min_value=0.0,
        max_value=0.15,
        value=0.03,
        step=0.01,
        format="%.2f",
        help="Annual inflation rate (0% - 15%)"
    )

with col2:
    tax_multiplier = st.slider(
        "💼 Tax Rate Multiplier",
        min_value=0.5,
        max_value=2.0,
        value=1.0,
        step=0.1,
        format="%.1fx",
        help="Multiply base tax rates (0.5x - 2.0x)"
    )

with col3:
    yield_multiplier = st.slider(
        "📊 Asset Yield Multiplier",
        min_value=0.0,
        max_value=2.0,
        value=1.0,
        step=0.1,
        format="%.1fx",
        help="Multiply asset yields (0x - 2.0x)"
    )

# Run simulation
if run_button or 'results' not in st.session_state:
    with st.spinner("Running simulation..."):
        results = run_simulation(
            seed=seed,
            horizon_years=horizon_years,
            initial_balance=initial_balance,
            monthly_income=monthly_income,
            monthly_expenses=monthly_expenses,
            monthly_debt=monthly_debt,
            debt_principal=debt_principal,
            assets=assets,
            inflation_rate=inflation_rate,
            tax_multiplier=tax_multiplier,
            yield_multiplier=yield_multiplier
        )
        st.session_state.results = results
        st.success("✅ Simulation complete!")

# Display results if available
if 'results' in st.session_state:
    results = st.session_state.results
    
    # Key metrics
    st.subheader("📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Final Net Worth",
            f"${results['final_net_worth']:,.0f}",
            delta=f"{results['net_worth_change']:+.1f}%"
        )
    
    with col2:
        st.metric(
            "Credit Score",
            f"{results['final_credit_score']:.0f}",
            delta=f"{results['final_credit_score'] - 650:+.0f}"
        )
    
    with col3:
        st.metric(
            "Vibe Score",
            f"{results['final_vibe_score']:.1f}/100",
            delta=f"{results['final_vibe_score'] - 50:+.1f}"
        )
    
    with col4:
        pet_state = PetState(results['final_pet_state'])
        config = get_pet_config(pet_state)
        st.markdown(
            f"""
            <div style="background-color: {config['color']}22; padding: 15px; border-radius: 8px; border: 2px solid {config['color']};">
                <div style="text-align: center; font-size: 2rem;">{config['emoji']}</div>
                <div style="text-align: center; font-weight: bold; color: {config['color']};">
                    {pet_state.value.upper()}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Charts
    st.subheader("📈 Performance Timeline")
    
    # Net Worth Chart
    fig_networth = go.Figure()
    
    fig_networth.add_trace(go.Scatter(
        x=results['days'],
        y=results['net_worth_values'],
        mode='lines',
        name='Net Worth',
        line=dict(color='#2E86AB', width=3),
        fill='tozeroy',
        fillcolor='rgba(46, 134, 171, 0.1)'
    ))
    
    fig_networth.update_layout(
        height=400,
        hovermode='x unified',
        xaxis_title="Day",
        yaxis_title="Net Worth ($)",
        template="plotly_white",
        showlegend=False
    )
    
    st.plotly_chart(fig_networth, use_container_width=True)
    
    # Vibe & Credit Scores
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("✨ Vibe Score")
        
        fig_vibe = go.Figure()
        
        fig_vibe.add_trace(go.Scatter(
            x=results['days'],
            y=results['vibe_scores'],
            mode='lines',
            name='Vibe Score',
            line=dict(color='#A23B72', width=3)
        ))
        
        # Pet state zones
        fig_vibe.add_hrect(y0=85, y1=100, fillcolor="green", opacity=0.1, line_width=0, annotation_text="THRIVING", annotation_position="top right")
        fig_vibe.add_hrect(y0=55, y1=85, fillcolor="yellow", opacity=0.1, line_width=0)
        fig_vibe.add_hrect(y0=25, y1=55, fillcolor="orange", opacity=0.1, line_width=0)
        fig_vibe.add_hrect(y0=0, y1=25, fillcolor="red", opacity=0.1, line_width=0, annotation_text="CRITICAL", annotation_position="bottom right")
        
        fig_vibe.update_layout(
            height=300,
            yaxis=dict(range=[0, 100]),
            xaxis_title="Day",
            yaxis_title="Vibe Score",
            template="plotly_white",
            showlegend=False
        )
        
        st.plotly_chart(fig_vibe, use_container_width=True)
    
    with col2:
        st.subheader("💳 Credit Score")
        
        fig_credit = go.Figure()
        
        fig_credit.add_trace(go.Scatter(
            x=results['days'],
            y=results['credit_scores'],
            mode='lines',
            name='Credit Score',
            line=dict(color='#F18F01', width=3)
        ))
        
        # Credit thresholds
        fig_credit.add_hline(y=740, line_dash="dash", line_color="green", annotation_text="Good Credit")
        fig_credit.add_hline(y=670, line_dash="dash", line_color="orange", annotation_text="Fair Credit")
        
        fig_credit.update_layout(
            height=300,
            yaxis=dict(range=[300, 850]),
            xaxis_title="Day",
            yaxis_title="Credit Score",
            template="plotly_white",
            showlegend=False
        )
        
        st.plotly_chart(fig_credit, use_container_width=True)
    
    # Pet State Widget
    st.subheader("🐾 Your Financial Pet")
    
    pet_state = PetState(results['final_pet_state'])
    config = get_pet_config(pet_state)
    
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, {config['color']}22, {config['color']}44);
            border: 3px solid {config['color']};
            border-radius: 15px;
            padding: 30px;
            text-align: center;
        ">
            <div style="font-size: 100px; margin: 20px 0;">
                {config['emoji']}
            </div>
            <h2 style="color: {config['color']}; margin: 10px 0;">
                {pet_state.value.upper()}
            </h2>
            <p style="font-size: 18px; color: #333;">
                {config['message']}
            </p>
            <p style="font-size: 24px; font-weight: bold; color: {config['color']};">
                Vibe Score: {results['final_vibe_score']:.1f}/100
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Event Log
    st.subheader("📋 Recent Events")
    
    recent_events = results['events'][-30:]  # Last 30 events
    
    event_html = "<div style='max-height: 400px; overflow-y: scroll; border: 1px solid #ddd; padding: 10px; border-radius: 5px;'>"
    
    for event in reversed(recent_events):
        icon = get_event_icon(EventType(event['type']))
        color = get_event_color(EventType(event['type']))
        
        event_html += f"""
        <div style='
            border-left: 3px solid {color};
            padding: 8px;
            margin: 5px 0;
            background: #f8f9fa;
        '>
            <strong>{icon} Day {event['day']}</strong><br>
            {event['description']}<br>
            <span style='color: {color}; font-weight: bold;'>
                ${abs(event['amount']):,.2f}
            </span>
        </div>
        """
    
    event_html += "</div>"
    st.markdown(event_html, unsafe_allow_html=True)
    
    # Export buttons
    st.subheader("📥 Export Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if PDF_AVAILABLE:
            pdf_bytes = generate_pdf_report(results)
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_bytes,
                file_name=f"future_wallet_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        else:
            st.info("Install reportlab for PDF export: `pip install reportlab`")
    
    with col2:
        json_data = json.dumps(results, indent=2)
        st.download_button(
            label="💾 Download JSON Data",
            data=json_data,
            file_name=f"simulation_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )

else:
    st.info("👈 Configure your simulation parameters in the sidebar and click 'Run Simulation'")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p>Future Wallet Dashboard | Built for DATAFEST'26</p>
        <p>Powered by Streamlit, Plotly, and Decimal Precision</p>
    </div>
    """,
    unsafe_allow_html=True
)
