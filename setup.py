"""
Setup configuration for Future Wallet
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="future-wallet",
    version="1.0.0",
    author="DATAFEST'26 Team",
    author_email="future-wallet@example.com",
    description="Deterministic Financial Simulation Engine for DATAFEST'26",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/AfrazAhmad11/future-wallet",
    project_urls={
        "Bug Reports": "https://github.com/AfrazAhmad11/future-wallet/issues",
        "Source": "https://github.com/AfrazAhmad11/future-wallet",
        "Documentation": "https://github.com/AfrazAhmad11/future-wallet#readme",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    py_modules=[
        "simulation_state",
        "simulation_engine",
        "simulation_engine_v2",
        "dag_resolver",
        "environmental_engine",
        "vibe_calculator",
        "main",
        "demo_phase2",
        "test_engine",
        "test_phase2",
        "test_phase3",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Science/Research",
        "Topic :: Office/Business :: Financial",
        "Topic :: Scientific/Engineering :: Mathematics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        # No external dependencies - uses standard library only!
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "mypy>=1.5.0",
            "black>=23.7.0",
            "flake8>=6.1.0",
        ],
        "gui": [
            "streamlit>=1.28.0",
            "plotly>=5.17.0",
            "matplotlib>=3.7.0",
            "reportlab>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "future-wallet=main:main",
            "future-wallet-demo=demo_phase2:run_comprehensive_demo",
            "future-wallet-test=test_engine:run_all_tests",
            "future-wallet-gui=gui.streamlit_dashboard:main",
        ],
    },
    keywords=[
        "finance",
        "simulation",
        "deterministic",
        "datafest",
        "financial-modeling",
        "economic-simulation",
        "monte-carlo",
    ],
    zip_safe=False,
    include_package_data=True,
)
