# 🎯 TOPOLOGY-ONLY OPTIMIZATION MODE

## Overview

This mode runs the TDA privacy framework with **topological optimization only**, using **actual bottleneck and Wasserstein distances** instead of the approximation.

## Key Changes

### 1. **New Topological Distance Metric**

**Old Method (Approximation):**
```python
# Simple persistence-based approximation
error = |Σpers₁ - Σpers₂| / (Σpers₁ + Σpers₂)
```

**New Method (Actual Distances):**
```python
# Average of 4 actual distances:
bottleneck_h0 = persim.bottleneck(H0_diagram1, H0_diagram2)
bottleneck_h1 = persim.bottleneck(H1_diagram1, H1_diagram2)
wasserstein_h0 = persim.wasserstein(H0_diagram1, H0_diagram2)
wasserstein_h1 = persim.wasserstein(H1_diagram1, H1_diagram2)

topological_error = (bottleneck_h0 + bottleneck_h1 + wasserstein_h0 + wasserstein_h1) / 4
```

### 2. **Modified Files**

**`tda_privacy/analysis/topology.py`:**
- Added `calculate_combined_topological_distance()` - Main method using 4 distances
- Added `calculate_wasserstein_distance()` - Wasserstein distance calculation
- Modified `calculate_bottleneck_distance()` - Now uses persim for actual distance
- Added `_calculate_bottleneck_approximation()` - Fallback if persim unavailable
- Added persim import with graceful fallback

**`tda_privacy/metrics/error_tracking.py`:**
- Updated `TopologicalErrorCalculator.calculate_error()` to use combined distance

**New File: `run_topology_only.py`:**
- Entry script for topology-only analysis
- Saves results to `results_topology_only/`
- Single dataset or batch mode

## Installation

### Install persim library:
```powershell
pip install persim
```

## Usage

### Single Dataset
```powershell
python run_topology_only.py --dataset circle
```

### Custom Displacements
```powershell
python run_topology_only.py --dataset dino --targets 1.0 5.0 10.0
```

### Batch Mode (Multiple Datasets)
```powershell
python run_topology_only.py
```

This will run on default datasets: circle, dino, star, bullseye, dots, x

### All Options
```powershell
python run_topology_only.py --help

Arguments:
  --dataset     Dataset name (e.g., circle, dino)
  --targets     Target displacements (default: 1.0 2.5 5.0 10.0 15.0 20.0)
  --iterations  Iterations per stage (default: 100)
  --increment   Stage increment % (default: 0.5)
```

## Output Structure

```
results_topology_only/
├── displacement_1.0%/
│   ├── topological.csv      ← Main result (topology-optimized)
│   ├── statistical.csv      ← Copy of topological (not optimized)
│   └── density.csv          ← Copy of topological (not optimized)
├── displacement_2.5%/
│   └── ...
├── displacement_5.0%/
│   └── ...
└── ...
```

**Note:** Only `topological.csv` contains meaningful results. The framework generates all three files, but statistical and density optimizations are effectively disabled (they use the same data as topological).

## How It Works

### 1. **Initialization**
```python
config = AnalysisConfig(
    target_displacements=[1.0, 2.5, 5.0, 10.0, 15.0, 20.0],
    iterations_per_stage=100,
    stage_increment=0.5,
    output_dir="results_topology_only"
)
```

### 2. **Incremental Growth (Same as Before)**
```
0% → 0.5% → 1.0% → 1.5% → ... → target
```

Each stage:
- Generate 100 candidates
- Calculate topological error using **4 distances**
- Pareto selection (max displacement for min error)
- Adaptive refinement (uniform displacement)

### 3. **Topological Error Calculation**
```python
# For each candidate:
diagram_original = compute_persistence(original_data)
diagram_current = compute_persistence(current_data)

# Calculate 4 distances
bottleneck_h0 = persim.bottleneck(diagram_original.h0, diagram_current.h0)
bottleneck_h1 = persim.bottleneck(diagram_original.h1, diagram_current.h1)
wasserstein_h0 = persim.wasserstein(diagram_original.h0, diagram_current.h0)
wasserstein_h1 = persim.wasserstein(diagram_original.h1, diagram_current.h1)

# Average all four
error = (bottleneck_h0 + bottleneck_h1 + wasserstein_h0 + wasserstein_h1) / 4
```

### 4. **Result Selection**
- Pareto front: Best displacement-error trade-offs
- Selection: Highest displacement from Pareto front
- Refinement: Ensure uniform displacement

## Example Run

```powershell
python run_topology_only.py --dataset circle --targets 5.0 10.0
```

**Output:**
```
================================================================================
TDA PRIVACY ANALYSIS - TOPOLOGY ONLY MODE
================================================================================
Dataset: circle
Topological Error: Average of Bottleneck H0/H1 + Wasserstein H0/H1
Target Displacements: [5.0, 10.0]%
Iterations per stage: 100
Stage increment: 0.5%
================================================================================

Loading dataset: data/circle.csv
✓ Loaded 142 points

================================================================================
TARGET DISPLACEMENT: 5.0%
================================================================================
Number of stages: 10 (0.5% increments)

Running Stage 1/10: Target 0.5%
  Pareto Selection:
    Topological: 23/100 candidates on front
    Selected: iteration 47, displacement 0.98%, error 0.004313
  
  Adaptive Refinement:
    ✓ All points above 0.25% threshold

... (stages 2-10) ...

✓ Completed 5.0% displacement
  Results saved to: results_topology_only/displacement_5.0%/

================================================================================
TARGET DISPLACEMENT: 10.0%
================================================================================
... (similar for 10%) ...

================================================================================
TOPOLOGY-ONLY ANALYSIS COMPLETE!
================================================================================

Results location: results_topology_only/

Generated files for each displacement:
  - topological.csv     (topology-optimized result)
  - statistical.csv     (identical to topological.csv - not used)
  - density.csv         (identical to topological.csv - not used)

Note: Only topological.csv contains meaningful results.
      Statistical and density optimization were disabled.
```

## Comparison with Original Framework

| Aspect | Original Framework | Topology-Only Mode |
|--------|-------------------|-------------------|
| **Optimization Types** | 3 independent (topo/stat/dens) | 1 (topology only) |
| **Topological Metric** | Persistence approximation | Actual bottleneck + Wasserstein |
| **Distance Components** | H1 only | H0 + H1 (both dimensions) |
| **Distances Calculated** | 1 (approx bottleneck) | 4 (bottleneck H0/H1, Wasserstein H0/H1) |
| **Final Error** | Single approximation | Average of 4 actual distances |
| **Output Folder** | `results/` | `results_topology_only/` |
| **Meaningful Files** | All 3 CSVs | Only topological.csv |

## Expected Results

### Performance Characteristics

**Topological Error (New Method):**
- More accurate than approximation
- Captures both H0 (connected components) and H1 (cycles/loops)
- Uses standard TDA distance metrics

**Expected Values:**
```
Displacement → Expected Topological Error (actual distances)
  1.0%  → 0.01 - 0.05  (excellent preservation)
  5.0%  → 0.05 - 0.15  (good preservation)
  10.0% → 0.10 - 0.30  (moderate changes)
  20.0% → 0.20 - 0.50  (significant changes)
```

Note: Values will be different from approximation method (not directly comparable).

## Backward Compatibility

### Original Framework Still Works
The changes are **non-breaking**:

- `tda_privacy/analysis/topology.py` has fallback for missing persim
- Old `calculate_bottleneck_distance()` behavior available via `_calculate_bottleneck_approximation()`
- Error tracker uses new method only if persim available

### To Use Original Framework
```powershell
# All original scripts still work:
python diff_privacy_monotonic.py
python batch_monotonic_analysis.py

# They use approximation if persim not installed
# Or can be updated to use new method
```

## Troubleshooting

### persim Import Error
```
Warning: persim not available. Install with: pip install persim
```

**Solution:**
```powershell
pip install persim
```

### Slow Performance
Actual bottleneck/Wasserstein calculations are slower than approximation.

**Expected Times:**
- Approximation: ~1 file/second
- Actual distances: ~0.2 files/second (5× slower)

For 10 stages × 100 iterations = ~8-10 minutes per dataset per displacement

**Solutions:**
- Reduce `--iterations` (e.g., 50 instead of 100)
- Reduce `--targets` (e.g., only 5.0 10.0 instead of all 6)
- Use batch mode overnight

### Empty Diagrams Warning
```
Warning: Bottleneck distance calculation failed: ...
```

Usually happens with very sparse data. The fallback approximation will be used automatically.

## Next Steps

### 1. Test Installation
```powershell
pip install persim
python run_topology_only.py --dataset circle --targets 5.0
```

### 2. Run Full Analysis
```powershell
# Batch mode on key datasets
python run_topology_only.py
```

### 3. Compare Results
```powershell
# Compare old vs new topological errors
python compare_topology_methods.py  # (create if needed)
```

## Files Modified/Created

### Modified:
1. `tda_privacy/analysis/topology.py` (added actual distance methods)
2. `tda_privacy/metrics/error_tracking.py` (updated to use combined distance)

### Created:
1. `run_topology_only.py` (main entry script)
2. `TOPOLOGY_ONLY_MODE.md` (this documentation)

### Unchanged:
- All other framework files (backward compatible)
- Original scripts still work
- Data files unchanged
