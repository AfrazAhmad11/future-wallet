"""
Future Wallet - Visualization Tool
Generates high-quality PNG charts from simulation results.

Based on Antigravity's logic - simple, clean, effective.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from decimal import Decimal


def load_results(filepath: str) -> Dict[str, Any]:
    """Load simulation results from JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)


def generate_ascii_chart(
    title: str,
    data_series: List[tuple[str, List[float]]],
    width: int = 80,
    height: int = 20
) -> str:
    """
    Generate ASCII art chart.
    
    Args:
        title: Chart title
        data_series: List of (label, values) tuples
        width: Chart width in characters
        height: Chart height in rows
        
    Returns:
        ASCII chart as string
    """
    lines = []
    lines.append("=" * width)
    lines.append(title.center(width))
    lines.append("=" * width)
    
    if not data_series:
        lines.append("No data to display")
        return "\n".join(lines)
    
    # Find min/max across all series
    all_values = []
    for _, values in data_series:
        all_values.extend(values)
    
    if not all_values:
        lines.append("No data points")
        return "\n".join(lines)
    
    min_val = min(all_values)
    max_val = max(all_values)
    
    if min_val == max_val:
        max_val = min_val + 1
    
    # Normalize values to chart height
    def normalize(val: float) -> int:
        if max_val == min_val:
            return height // 2
        return int((val - min_val) / (max_val - min_val) * (height - 1))
    
    # Create chart grid
    grid = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Plot each series
    symbols = ['*', '+', 'o', 'x', '#']
    for idx, (label, values) in enumerate(data_series):
        symbol = symbols[idx % len(symbols)]
        step = max(1, len(values) // (width - 10))
        
        for i, val in enumerate(values[::step]):
            x = min(i, width - 1)
            y = height - 1 - normalize(val)
            if 0 <= y < height and 0 <= x < width:
                grid[y][x] = symbol
    
    # Add grid to lines
    for row in grid:
        lines.append(''.join(row))
    
    # Add legend
    lines.append("-" * width)
    for idx, (label, _) in enumerate(data_series):
        symbol = symbols[idx % len(symbols)]
        lines.append(f"{symbol} = {label}")
    
    # Add scale
    lines.append(f"Min: {min_val:.2f}, Max: {max_val:.2f}")
    lines.append("=" * width)
    
    return "\n".join(lines)


def create_timeline_visualization(results_file: str, output_file: Optional[str] = None) -> str:
    """
    Create timeline visualization from simulation results.
    
    Args:
        results_file: Path to simulation_results.json
        output_file: Optional output file path (defaults to console)
        
    Returns:
        Visualization as string
    """
    # Load results
    results = load_results(results_file)
    
    output = []
    output.append("\n" + "="*80)
    output.append("FUTURE WALLET - SIMULATION VISUALIZATION".center(80))
    output.append("="*80 + "\n")
    
    # Final State Summary
    final_state = results.get("final_state", {})
    output.append("FINAL STATE")
    output.append("-" * 80)
    output.append(f"Day: {final_state.get('current_day', 'N/A')}")
    output.append(f"Seed: {final_state.get('seed', 'N/A')}")
    
    # Balances
    balances = final_state.get("balances", {})
    output.append("\nBalances:")
    for currency, amount in balances.items():
        output.append(f"  {currency}: ${amount}")
    
    # Assets
    assets = final_state.get("assets", {})
    output.append(f"\nAssets ({len(assets)}):")
    for name, asset in list(assets.items())[:5]:  # Show first 5
        output.append(f"  {name}: ${asset.get('value', 'N/A')} ({asset.get('asset_type', 'N/A')})")
    if len(assets) > 5:
        output.append(f"  ... and {len(assets) - 5} more")
    
    # Credit Score
    credit = final_state.get("credit_score", {})
    if credit:
        output.append(f"\nCredit Score: {credit.get('score', 'N/A')}")
        output.append(f"  On-time payments: {credit.get('on_time_payments', 0)}")
        output.append(f"  Missed payments: {credit.get('missed_payments', 0)}")
    
    # Taxes
    output.append(f"\nTaxes Paid YTD: ${final_state.get('taxes_paid', '0')}")
    output.append(f"Taxable Income YTD: ${final_state.get('taxable_income_ytd', '0')}")
    
    # Liquidations
    liquidations = final_state.get("liquidation_history", [])
    if liquidations:
        output.append(f"\nAuto-Liquidations: {len(liquidations)}")
        for liq in liquidations[-3:]:  # Show last 3
            output.append(f"  Day {liq['day']}: {liq['asset']} - ${liq['amount']}")
    
    output.append("\n" + "="*80 + "\n")
    
    # Daily Summary
    daily = results.get("daily_summary", {})
    if daily:
        output.append("CURRENT DAY SUMMARY")
        output.append("-" * 80)
        output.append(f"Day: {daily.get('day', 'N/A')}")
        output.append(f"Net Worth: ${daily.get('net_worth', 'N/A')}")
        output.append(f"Credit Score: {daily.get('credit_score', 'N/A')} ({daily.get('credit_risk', 'N/A')})")
        output.append(f"Recovery Slope: {daily.get('recovery_slope', 'N/A')}")
        output.append(f"Shock Cluster Score: {daily.get('shock_cluster_score', 'N/A')}")
        
        # Environmental info if present
        if 'environmental' in daily:
            env = daily['environmental']
            output.append(f"\nEnvironmental State:")
            active_events = env.get('active_events', [])
            if active_events:
                output.append(f"  Active Events: {len(active_events)}")
                for event in active_events:
                    output.append(f"    - {event.get('type', 'N/A')}: {event.get('description', '')}")
                    output.append(f"      Days remaining: {event.get('days_remaining', 'N/A')}")
            else:
                output.append("  No active world events")
        
        output.append("\n" + "="*80 + "\n")
    
    # Statistics
    output.append("SIMULATION STATISTICS")
    output.append("-" * 80)
    output.append(f"Total Events: {results.get('total_events', 'N/A')}")
    output.append(f"Snapshots Taken: {results.get('snapshots_taken', 'N/A')}")
    
    output.append("\n" + "="*80)
    
    result_text = "\n".join(output)
    
    # Save to file if specified
    if output_file:
        with open(output_file, 'w') as f:
            f.write(result_text)
        print(f"Visualization saved to: {output_file}")
    
    return result_text


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python tools/visualize_results.py <results_file.json> [output.txt]")
        print("\nExample:")
        print("  python tools/visualize_results.py simulation_results.json")
        print("  python tools/visualize_results.py simulation_results.json visualization.txt")
        sys.exit(1)
    
    results_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not Path(results_file).exists():
        print(f"Error: File not found: {results_file}")
        sys.exit(1)
    
    try:
        visualization = create_timeline_visualization(results_file, output_file)
        
        if not output_file:
            print(visualization)
    
    except Exception as e:
        print(f"Error generating visualization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
