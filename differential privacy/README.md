# TDA Privacy Analysis

Topological Data Analysis with Differential Privacy using Pareto optimization and adaptive refinement.

## Quick Start

```powershell
# Run analysis on all datasets
python diff_privacy.py
```

## Documentation

All documentation is in the **`docs/`** directory:

- **[docs/ALGORITHM.md](docs/ALGORITHM.md)** - Formal algorithm specification
- **[docs/README.md](docs/README.md)** - Complete documentation (40KB)
- **[docs/QUICKSTART_BOTH_MODES.md](docs/QUICKSTART_BOTH_MODES.md)** - Quick start guide
- **[docs/PARETO_IMPLEMENTATION_SUMMARY.md](docs/PARETO_IMPLEMENTATION_SUMMARY.md)** - Implementation details

## Main Scripts

- **`diff_privacy.py`** - Main analysis script
- **`tda_privacy_analyzer.py`** - Core analyzer with Pareto optimization
- **`pareto_selection.py`** - Multi-objective Pareto front optimization
- **`adaptive_refinement.py`** - Deficit-based refinement for underperformers
- **`test_pareto.py`** - Test script for Pareto approach

## Directory Structure

```
├── data/                       # Input datasets (CSV files)
├── results/                    # Analysis output (current)
│   ├── ANALYSIS_SUMMARY.csv   # Metrics for all stages
│   └── displacement_X.X%/     # Final target results
├── docs/                      # All documentation
├── tda_privacy/              # Core library modules
├── archive_old_results/      # Archived test/debug results
└── comparative_analysis/     # Comparison visualizations
```

## Output

Results are saved to `results/` directory:
- **ANALYSIS_SUMMARY.csv** - Comprehensive metrics for every incremental stage
- **displacement_X.X%/** - Final target displacement data (CSV + visualizations)

## Key Features

- **Pareto Multi-Objective Optimization**: No weighted scoring, equal treatment of displacement and error
- **Adaptive Refinement**: Re-perturb underperformers (50% threshold, 50% deficit application)
- **Incremental Stages**: 0.5% increments (0.5% → 1.0% → 1.5% → ... → target)
- **Three Independent Paths**: Topological, Statistical, and Density optimization
- **Error Tolerance**: 25% spike protection to prevent quality degradation
