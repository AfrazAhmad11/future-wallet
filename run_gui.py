"""
Future Wallet - GUI Launcher
Quick launcher for the Streamlit dashboard (for development/testing).

Usage:
    python run_gui.py
    
Or after installation:
    future-wallet-gui
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Launch the Streamlit dashboard."""
    dashboard_path = Path(__file__).parent / "gui" / "streamlit_dashboard.py"
    
    if not dashboard_path.exists():
        print(f"Error: Dashboard not found at {dashboard_path}")
        sys.exit(1)
    
    print("🚀 Launching Future Wallet Interactive Dashboard...")
    print("📊 Dashboard will open in your default browser")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        subprocess.run([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(dashboard_path),
            "--theme.base=dark",
            "--theme.primaryColor=#667eea",
            "--theme.backgroundColor=#0e1117",
            "--theme.secondaryBackgroundColor=#262730",
        ])
    except KeyboardInterrupt:
        print("\n\n✅ Dashboard stopped")
    except FileNotFoundError:
        print("\n❌ Error: Streamlit not installed!")
        print("\nInstall GUI dependencies with:")
        print("  pip install streamlit plotly matplotlib reportlab")
        print("\nOr install with GUI extras:")
        print("  pip install -e \".[gui]\"")
        sys.exit(1)

if __name__ == "__main__":
    main()
