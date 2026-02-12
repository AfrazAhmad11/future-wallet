# Future Wallet - Interactive GUI Dashboard 🎨

## Overview

The Future Wallet GUI provides a **real-time, interactive Streamlit dashboard** for financial simulation with What-If analysis and animated Pet State visualization.

---

## 🌟 Features

### 1. Real-Time What-If Analysis
- **Income Multiplier**: Simulate salary changes, raises, or pay cuts
- **Expense Multiplier**: Model inflation or frugal living
- **Tax Multiplier**: Analyze impact of tax policy changes
- **Yield Multiplier**: Explore bull/bear market scenarios

**All changes update charts instantly!**

### 2. Pet State Widget 🐾
Animated emoji visualization of your financial health:

- 🌟 **Thriving** (85-100): Excellent financial health
- 😊 **Content** (70-84): Good shape, comfortable runway
- 😌 **Stable** (50-69): Financially stable, room for improvement
- 😰 **Stressed** (35-49): Financial pressure detected
- 😫 **Panic** (20-34): Critical stress, immediate action needed
- 🆘 **Critical** (0-19): Severe financial crisis

### 3. Interactive Charts
- **Net Worth Timeline**: Track wealth accumulation over time
- **Credit Score Tracking**: Monitor credit health (300-850)
- **Asset Allocation**: Visualize portfolio breakdown

### 4. Detailed Metrics
- Net worth, cash balance, credit score
- Asset and liability breakdown
- Recovery slope and shock cluster score
- Real-time recommendations

---

## 🚀 Installation

### Quick Start

```bash
# Install GUI dependencies
pip install -r requirements-gui.txt

# Or install with setup.py
pip install -e ".[gui]"
```

### Dependencies
- `streamlit>=1.28.0` - Interactive web framework
- `plotly>=5.17.0` - Interactive charts
- `matplotlib>=3.7.0` - Additional plotting
- `reportlab>=4.0.0` - PDF generation

---

## 🎯 Usage

### Method 1: Direct Launch (Development)

```bash
python run_gui.py
```

### Method 2: Streamlit Command

```bash
streamlit run gui/streamlit_dashboard.py
```

### Method 3: Console Script (After Installation)

```bash
future-wallet-gui
```

The dashboard will automatically open in your default browser at `http://localhost:8501`

---

## 🎮 How to Use

### 1. Basic Simulation

1. **Set Parameters** in the sidebar:
   - Simulation Days (30-730)
   - Random Seed (for reproducibility)

2. **Adjust What-If Sliders**:
   - Move any slider to see instant impact
   - Default is 1.0 (normal conditions)
   - >1.0 = increase, <1.0 = decrease

3. **Run Simulation**:
   - Click "🚀 Run Simulation" button
   - Dashboard updates with new results

### 2. What-If Scenarios

#### Scenario: "What if I get a 20% raise?"
- Set **Income Multiplier** to **1.2**
- Keep other sliders at 1.0
- Click Run
- Watch net worth increase!

#### Scenario: "What if inflation hits 15%?"
- Set **Expense Multiplier** to **1.15**
- Keep other sliders at 1.0
- Click Run
- See the Pet State react to stress!

#### Scenario: "What if we enter a bear market?"
- Set **Yield Multiplier** to **0.5**
- Click Run
- Watch asset values and net worth adjust

#### Scenario: "What if taxes increase by 30%?"
- Set **Tax Multiplier** to **1.3**
- Click Run
- See impact on disposable income

### 3. Interpreting Pet State

The Pet State widget calculates a financial health score (0-100) based on:

- **Net Worth** (40 points max)
- **Liquidity Ratio** (25 points max) - cash runway
- **Credit Score** (20 points max)
- **Recovery Trend** (10 points max)
- **Shock Penalty** (up to -5 points)

**Example Scores:**
- 90+: 🌟 Thriving - $100K+ net worth, 6+ months runway
- 75: 😊 Content - $50K net worth, 3 months runway
- 55: 😌 Stable - Positive net worth, 1 month runway
- 40: 😰 Stressed - Low liquidity, recent shocks
- 25: 😫 Panic - Negative balance or critical stress
- 10: 🆘 Critical - Severe financial crisis

---

## 📊 Dashboard Sections

### Top Metrics Bar
- **Net Worth**: Total assets - liabilities
- **Cash Balance**: Liquid USD available
- **Credit Score**: Current credit score
- **Total Assets**: Sum of all asset values

### Pet State Widget (Center)
- Animated emoji showing current vibe
- Numerical score (0-100)
- Vibe state name
- Descriptive message
- Actionable recommendations

### Interactive Charts
1. **Net Worth Timeline**
   - Line chart showing wealth over time
   - Filled area for visual impact
   - Hover for exact values

2. **Credit Score Tracking**
   - Credit score timeline
   - Color-coded ranges (Poor/Fair/Good/Very Good/Excellent)
   - Track credit evolution

3. **Asset Allocation**
   - Pie chart of asset breakdown
   - Color-coded by type:
     - 🟢 Green: Liquid assets
     - 🔵 Blue: Yield-generating assets
     - 🟠 Orange: Illiquid assets

### Detailed State Expander
- Complete asset list with values
- All liabilities with interest rates
- Recovery slope and shock cluster metrics

---

## 🎨 Customization

### Theme
The dashboard uses a dark theme optimized for financial data visualization:
- Primary color: `#667eea` (purple-blue)
- Background: `#0e1117` (dark gray)
- Accent: `#262730` (lighter gray)

### Custom Scenarios
Edit `gui/streamlit_dashboard.py` to customize:
- Default simulation parameters
- Initial assets and liabilities
- Chart colors and styles
- Pet State thresholds

---

## 🧪 Example Sessions

### Session 1: Conservative Planning
```
Income Multiplier: 1.0
Expense Multiplier: 0.8  (frugal living)
Tax Multiplier: 1.0
Yield Multiplier: 1.1    (moderate growth)

Result: Steady wealth accumulation, stable credit
Pet State: 😊 Content
```

### Session 2: Economic Crisis
```
Income Multiplier: 0.8   (pay cut)
Expense Multiplier: 1.2  (inflation)
Tax Multiplier: 1.1      (higher taxes)
Yield Multiplier: 0.6    (bear market)

Result: Net worth decline, stress signals
Pet State: 😰 Stressed → 😫 Panic
```

### Session 3: Boom Times
```
Income Multiplier: 1.3   (promotion)
Expense Multiplier: 1.0
Tax Multiplier: 0.9      (tax break)
Yield Multiplier: 1.5    (bull market)

Result: Rapid wealth growth, excellent health
Pet State: 🌟 Thriving
```

---

## 🔧 Technical Details

### Architecture
- **Frontend**: Streamlit (reactive web framework)
- **Charts**: Plotly (interactive, zoomable)
- **State Management**: Streamlit session state
- **Integration**: Direct import from `simulation_engine_v2.py`

### Global Multiplier Integration
The What-If sliders directly modify the `GlobalMultiplier` object:

```python
custom_multiplier = GlobalMultiplier(
    income_multiplier=Decimal(str(income_mult)),
    expense_multiplier=Decimal(str(expense_mult)),
    tax_multiplier=Decimal(str(tax_mult)),
    yield_multiplier=Decimal(str(yield_mult))
)
```

This ensures:
- ✅ Real-time updates
- ✅ Deterministic results
- ✅ Consistent with core engine

### Vibe Calculation
See `vibe_calculator.py` for the scoring algorithm. Key factors:
- Net worth buckets (exponential weighting)
- Liquidity ratio (months of runway)
- Credit score normalization
- Recovery trend analysis
- Shock cluster penalties

---

## 📝 Notes

- **Performance**: 365-day simulation runs in ~1-2 seconds
- **Responsiveness**: Charts update instantly on slider changes
- **Browser**: Works in Chrome, Firefox, Safari, Edge
- **Port**: Default `8501` (configurable)
- **Refresh**: Use browser refresh or re-run simulation

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'streamlit'"
```bash
pip install -r requirements-gui.txt
```

### "Dashboard won't load"
- Check firewall settings
- Try a different port: `streamlit run gui/streamlit_dashboard.py --server.port 8502`
- Clear browser cache

### "Charts not updating"
- Click "🚀 Run Simulation" button after changing sliders
- Check browser console for errors
- Try hard refresh (Ctrl+Shift+R)

### "Pet State stuck"
- Simulation may not have completed
- Check terminal for errors
- Re-run simulation

---

## 🎓 For DATAFEST'26 Judges

### Key Highlights:
1. **Real-time What-If Analysis**: Instant feedback on financial decisions
2. **Visual Innovation**: Pet State widget for accessible financial health
3. **Production Quality**: Polished UI with professional charts
4. **Technical Excellence**: Seamless integration with deterministic engine
5. **User Experience**: Intuitive sliders, clear visualizations

### Demo Script:
1. Show default state (😌 Stable)
2. Simulate raise (Income +30%) → 🌟 Thriving
3. Simulate crisis (all negative) → 😫 Panic
4. Highlight chart interactivity (hover, zoom)
5. Show detailed state breakdown

---

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Documentation](https://plotly.com/python/)
- [Main README](README.md)
- [Phase 2 Guide](README_PHASE2.md)

---

**Built with ❤️ for DATAFEST'26**

Interactive dashboard by AfrazAhmad11
