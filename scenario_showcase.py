"""
Future Wallet - Simulation Showcase Visualization
Compares three economic scenarios:
1. Stable Economy (baseline)
2. 10-Year Recession (prolonged downturn)
3. Black Swan Crisis (sudden shock)
"""

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from decimal import Decimal
from typing import List, Dict, Any
import json

from simulation_state import SimulationState, Asset, AssetType
from simulation_engine import SimulationEngine, SimulationInputs, RecurringEvent, FinancialEvent, Liability, EventType
from dag_executor import DAGExecutor
from tax_calculator import TaxCalculator
from credit_score_module import CreditScoreMetrics, calculate_debt_ratio
from vibe_calculator import VibeCalculator, PetState


class ScenarioSimulator:
    """Runs simulations under different economic scenarios."""
    
    def __init__(self, seed: int = 42):
        self.seed = seed
        self.horizon_days = 365 * 3  # 3 years
    
    def create_base_inputs(self) -> SimulationInputs:
        """Create baseline simulation inputs."""
        initial_balances = {"USD": Decimal("20000.00")}
        
        initial_assets = [
            Asset(
                name="Emergency Fund",
                asset_type=AssetType.LIQUID,
                value=Decimal("15000.00"),
                currency="USD"
            ),
            Asset(
                name="Index Fund",
                asset_type=AssetType.YIELD_GENERATING,
                value=Decimal("100000.00"),
                currency="USD"
            ),
            Asset(
                name="Real Estate",
                asset_type=AssetType.ILLIQUID,
                value=Decimal("300000.00"),
                currency="USD"
            )
        ]
        
        recurring_income = [
            RecurringEvent(
                event_type=EventType.INCOME,
                amount=Decimal("7000.00"),
                frequency_days=30,
                start_day=0,
                description="Monthly Salary",
                currency="USD"
            )
        ]
        
        recurring_expenses = [
            RecurringEvent(
                event_type=EventType.EXPENSE,
                amount=Decimal("2500.00"),
                frequency_days=30,
                start_day=0,
                description="Rent",
                currency="USD"
            ),
            RecurringEvent(
                event_type=EventType.EXPENSE,
                amount=Decimal("800.00"),
                frequency_days=30,
                start_day=0,
                description="Living Expenses",
                currency="USD"
            ),
        ]
        
        liabilities = [
            Liability(
                name="Mortgage",
                principal=Decimal("200000.00"),
                interest_rate=Decimal("0.035"),
                payment_amount=Decimal("1200.00"),
                payment_frequency_days=30,
                start_day=0,
                currency="USD"
            )
        ]
        
        # Add daily yield
        one_time_events = []
        for day in range(self.horizon_days + 1):
            yield_amount = Decimal("100000.00") * Decimal("0.00019")  # 7% annual
            one_time_events.append(
                FinancialEvent(
                    day=day,
                    event_type=EventType.YIELD_DISTRIBUTION,
                    amount=yield_amount,
                    currency="USD",
                    description="Index Fund Yield"
                )
            )
        
        return SimulationInputs(
            initial_balances=initial_balances,
            initial_assets=initial_assets,
            recurring_income=recurring_income,
            recurring_expenses=recurring_expenses,
            one_time_events=one_time_events,
            liabilities=liabilities
        )
    
    def run_stable_economy(self) -> Dict[str, List[Any]]:
        """Scenario 1: Stable economy with normal conditions."""
        print("Running Stable Economy scenario...")
        inputs = self.create_base_inputs()
        
        state = SimulationState(self.seed, inputs.initial_balances, inputs.initial_assets)
        tax_calc = TaxCalculator()
        dag = DAGExecutor(state, tax_calc)
        credit = CreditScoreMetrics()
        vibe = VibeCalculator()
        
        engine = SimulationEngine(self.seed, inputs, self.horizon_days)
        
        metrics = {
            'days': [],
            'balance': [],
            'net_worth': [],
            'credit_score': [],
            'vibe_score': [],
            'pet_state': []
        }
        
        for day in range(self.horizon_days + 1):
            events = engine._get_events_for_day(day)
            dag.execute_daily_cycle(day, events)
            
            # Update metrics
            total_liabilities = sum(lib.principal for lib in inputs.liabilities)
            debt_ratio = calculate_debt_ratio(total_liabilities, state.get_total_net_worth())
            payment_success = state.get_balance("USD") >= 0
            
            credit.calculate_next_score(debt_ratio, payment_success, 0)
            vibe_score = vibe.calculate_vibe_score(state)
            pet_state = vibe.get_pet_state(vibe_score)
            
            if day % 30 == 0:  # Record monthly
                metrics['days'].append(day)
                metrics['balance'].append(float(state.get_balance("USD")))
                metrics['net_worth'].append(float(state.get_total_net_worth()))
                metrics['credit_score'].append(float(credit.current_score))
                metrics['vibe_score'].append(float(vibe_score))
                metrics['pet_state'].append(pet_state.value)
            
            state.advance_day()
        
        return metrics
    
    def run_recession(self) -> Dict[str, List[Any]]:
        """Scenario 2: 10-year recession with reduced yields and income shocks."""
        print("Running 10-Year Recession scenario...")
        inputs = self.create_base_inputs()
        
        # Reduce yields by 50%
        for event in inputs.one_time_events:
            if event.event_type == EventType.YIELD_DISTRIBUTION:
                event.amount *= Decimal("0.5")
        
        # Add income reduction events
        for month in range(1, 37):  # 3 years
            if month % 6 == 0:  # Every 6 months
                inputs.one_time_events.append(
                    FinancialEvent(
                        day=month * 30,
                        event_type=EventType.EXPENSE,
                        amount=Decimal("2000.00"),
                        currency="USD",
                        description="Recession-related expense"
                    )
                )
        
        state = SimulationState(self.seed + 1, inputs.initial_balances, inputs.initial_assets)
        tax_calc = TaxCalculator()
        dag = DAGExecutor(state, tax_calc)
        credit = CreditScoreMetrics()
        vibe = VibeCalculator()
        
        engine = SimulationEngine(self.seed + 1, inputs, self.horizon_days)
        
        metrics = {
            'days': [],
            'balance': [],
            'net_worth': [],
            'credit_score': [],
            'vibe_score': [],
            'pet_state': []
        }
        
        for day in range(self.horizon_days + 1):
            events = engine._get_events_for_day(day)
            dag.execute_daily_cycle(day, events)
            
            total_liabilities = sum(lib.principal for lib in inputs.liabilities)
            debt_ratio = calculate_debt_ratio(total_liabilities, state.get_total_net_worth())
            payment_success = state.get_balance("USD") >= 0
            
            credit.calculate_next_score(debt_ratio, payment_success, 0)
            vibe_score = vibe.calculate_vibe_score(state)
            pet_state = vibe.get_pet_state(vibe_score)
            
            if day % 30 == 0:
                metrics['days'].append(day)
                metrics['balance'].append(float(state.get_balance("USD")))
                metrics['net_worth'].append(float(state.get_total_net_worth()))
                metrics['credit_score'].append(float(credit.current_score))
                metrics['vibe_score'].append(float(vibe_score))
                metrics['pet_state'].append(pet_state.value)
            
            state.advance_day()
        
        return metrics
    
    def run_black_swan(self) -> Dict[str, List[Any]]:
        """Scenario 3: Black Swan crisis with sudden 40% asset value drop."""
        print("Running Black Swan Crisis scenario...")
        inputs = self.create_base_inputs()
        
        state = SimulationState(self.seed + 2, inputs.initial_balances, inputs.initial_assets)
        tax_calc = TaxCalculator()
        dag = DAGExecutor(state, tax_calc)
        credit = CreditScoreMetrics()
        vibe = VibeCalculator()
        
        engine = SimulationEngine(self.seed + 2, inputs, self.horizon_days)
        
        metrics = {
            'days': [],
            'balance': [],
            'net_worth': [],
            'credit_score': [],
            'vibe_score': [],
            'pet_state': []
        }
        
        black_swan_day = 180  # Day 180 (6 months in)
        
        for day in range(self.horizon_days + 1):
            # Trigger Black Swan event
            if day == black_swan_day:
                print(f"🦢 BLACK SWAN EVENT on day {day}!")
                # Crash asset values by 40%
                for asset in state.assets.values():
                    if asset.asset_type == AssetType.YIELD_GENERATING:
                        asset.value *= Decimal("0.6")
            
            events = engine._get_events_for_day(day)
            
            # Reduce yields by 80% after Black Swan
            if day >= black_swan_day:
                for event in events:
                    if event.event_type == EventType.YIELD_DISTRIBUTION:
                        event.amount *= Decimal("0.2")
            
            dag.execute_daily_cycle(day, events)
            
            total_liabilities = sum(lib.principal for lib in inputs.liabilities)
            debt_ratio = calculate_debt_ratio(total_liabilities, state.get_total_net_worth())
            payment_success = state.get_balance("USD") >= 0
            
            # Restructuring event on Black Swan day
            restructuring = 1 if day == black_swan_day else 0
            credit.calculate_next_score(debt_ratio, payment_success, restructuring)
            
            vibe_score = vibe.calculate_vibe_score(state)
            pet_state = vibe.get_pet_state(vibe_score)
            
            if day % 30 == 0:
                metrics['days'].append(day)
                metrics['balance'].append(float(state.get_balance("USD")))
                metrics['net_worth'].append(float(state.get_total_net_worth()))
                metrics['credit_score'].append(float(credit.current_score))
                metrics['vibe_score'].append(float(vibe_score))
                metrics['pet_state'].append(pet_state.value)
            
            state.advance_day()
        
        return metrics


def create_comparison_visualization(stable: Dict, recession: Dict, black_swan: Dict):
    """Create comprehensive comparison visualization."""
    print("Creating visualization...")
    
    # Create figure with subplots
    fig = plt.figure(figsize=(16, 12))
    gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.3, wspace=0.3)
    
    # Convert days to months for x-axis
    stable_months = [d / 30 for d in stable['days']]
    recession_months = [d / 30 for d in recession['days']]
    black_swan_months = [d / 30 for d in black_swan['days']]
    
    # 1. Net Worth Comparison
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(stable_months, stable['net_worth'], 'g-', linewidth=2, label='Stable Economy')
    ax1.plot(recession_months, recession['net_worth'], 'orange', linewidth=2, label='10-Year Recession')
    ax1.plot(black_swan_months, black_swan['net_worth'], 'r-', linewidth=2, label='Black Swan Crisis')
    ax1.axvline(x=6, color='red', linestyle='--', alpha=0.5, label='Black Swan Event')
    ax1.set_xlabel('Time (Months)', fontsize=12)
    ax1.set_ylabel('Net Worth ($)', fontsize=12)
    ax1.set_title('Net Worth Trajectory Across Economic Scenarios', fontsize=14, fontweight='bold')
    ax1.legend(loc='best')
    ax1.grid(True, alpha=0.3)
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    
    # 2. Credit Score
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(stable_months, stable['credit_score'], 'g-', linewidth=2, label='Stable')
    ax2.plot(recession_months, recession['credit_score'], 'orange', linewidth=2, label='Recession')
    ax2.plot(black_swan_months, black_swan['credit_score'], 'r-', linewidth=2, label='Black Swan')
    ax2.axhline(y=740, color='blue', linestyle='--', alpha=0.5, label='Good Credit Threshold')
    ax2.set_xlabel('Time (Months)', fontsize=11)
    ax2.set_ylabel('Credit Score', fontsize=11)
    ax2.set_title('Credit Score Evolution', fontsize=12, fontweight='bold')
    ax2.legend(loc='best', fontsize=9)
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([300, 850])
    
    # 3. Vibe Score
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(stable_months, stable['vibe_score'], 'g-', linewidth=2, label='Stable')
    ax3.plot(recession_months, recession['vibe_score'], 'orange', linewidth=2, label='Recession')
    ax3.plot(black_swan_months, black_swan['vibe_score'], 'r-', linewidth=2, label='Black Swan')
    
    # Add pet state zones
    ax3.axhspan(85, 100, alpha=0.1, color='green', label='Thriving')
    ax3.axhspan(55, 85, alpha=0.1, color='yellow', label='Content-Happy')
    ax3.axhspan(25, 55, alpha=0.1, color='orange', label='Anxious-Stressed')
    ax3.axhspan(0, 25, alpha=0.1, color='red', label='Critical')
    
    ax3.set_xlabel('Time (Months)', fontsize=11)
    ax3.set_ylabel('Vibe Score', fontsize=11)
    ax3.set_title('Financial Vibe Score & Pet State', fontsize=12, fontweight='bold')
    ax3.legend(loc='best', fontsize=8)
    ax3.grid(True, alpha=0.3)
    ax3.set_ylim([0, 100])
    
    # 4. Cash Balance
    ax4 = fig.add_subplot(gs[2, 0])
    ax4.plot(stable_months, stable['balance'], 'g-', linewidth=2, label='Stable')
    ax4.plot(recession_months, recession['balance'], 'orange', linewidth=2, label='Recession')
    ax4.plot(black_swan_months, black_swan['balance'], 'r-', linewidth=2, label='Black Swan')
    ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
    ax4.set_xlabel('Time (Months)', fontsize=11)
    ax4.set_ylabel('Cash Balance ($)', fontsize=11)
    ax4.set_title('Liquid Cash Position', fontsize=12, fontweight='bold')
    ax4.legend(loc='best')
    ax4.grid(True, alpha=0.3)
    ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1000:.0f}K'))
    
    # 5. Summary Statistics Table
    ax5 = fig.add_subplot(gs[2, 1])
    ax5.axis('off')
    
    summary_data = [
        ['Metric', 'Stable', 'Recession', 'Black Swan'],
        ['Final Net Worth', f"${stable['net_worth'][-1]/1000:.0f}K", 
         f"${recession['net_worth'][-1]/1000:.0f}K", 
         f"${black_swan['net_worth'][-1]/1000:.0f}K"],
        ['Final Credit', f"{stable['credit_score'][-1]:.0f}", 
         f"{recession['credit_score'][-1]:.0f}", 
         f"{black_swan['credit_score'][-1]:.0f}"],
        ['Final Vibe', f"{stable['vibe_score'][-1]:.1f}", 
         f"{recession['vibe_score'][-1]:.1f}", 
         f"{black_swan['vibe_score'][-1]:.1f}"],
        ['Final Pet State', stable['pet_state'][-1].upper(), 
         recession['pet_state'][-1].upper(), 
         black_swan['pet_state'][-1].upper()],
        ['Net Worth Change', 
         f"{((stable['net_worth'][-1] - stable['net_worth'][0]) / stable['net_worth'][0] * 100):.1f}%",
         f"{((recession['net_worth'][-1] - recession['net_worth'][0]) / recession['net_worth'][0] * 100):.1f}%",
         f"{((black_swan['net_worth'][-1] - black_swan['net_worth'][0]) / black_swan['net_worth'][0] * 100):.1f}%"]
    ]
    
    table = ax5.table(cellText=summary_data, cellLoc='center', loc='center',
                     colWidths=[0.3, 0.23, 0.23, 0.23])
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 2)
    
    # Style header row
    for i in range(4):
        table[(0, i)].set_facecolor('#4CAF50')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    ax5.set_title('3-Year Scenario Comparison', fontsize=12, fontweight='bold', pad=20)
    
    plt.suptitle('Future Wallet: Economic Scenario Analysis', 
                 fontsize=16, fontweight='bold', y=0.995)
    
    # Save figure
    plt.savefig('scenario_comparison.png', dpi=300, bbox_inches='tight')
    print("✅ Visualization saved as 'scenario_comparison.png'")
    
    plt.show()


def main():
    """Run all scenarios and create visualization."""
    simulator = ScenarioSimulator(seed=42)
    
    # Run scenarios
    stable = simulator.run_stable_economy()
    recession = simulator.run_recession()
    black_swan = simulator.run_black_swan()
    
    # Save raw data
    results = {
        'stable_economy': stable,
        'recession': recession,
        'black_swan_crisis': black_swan
    }
    
    with open('scenario_data.json', 'w') as f:
        json.dump(results, f, indent=2)
    print("✅ Raw data saved as 'scenario_data.json'")
    
    # Create visualization
    create_comparison_visualization(stable, recession, black_swan)
    
    print("\n" + "="*80)
    print("SCENARIO COMPARISON COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
