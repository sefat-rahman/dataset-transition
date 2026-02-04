# New Point Manipulation Framework

## Overview

This framework implements multiple point manipulation methods (removal and addition) with a unified pipeline:
1. Gradual manipulation (save all intermediate frames as CSV)
2. Final frame optimization (3 strategies: topology, statistical, density)
3. All results saved as CSV only (no visualization)

## Directory Structure

```
Result_New/
├── Removal/
│   ├── 25%/          # Reduce to 25% of original
│   │   ├── FPS/
│   │   ├── ANTI_FPS/
│   │   └── RANDOM/
│   └── 50%/          # Reduce to 50% of original
│       ├── FPS/
│       ├── ANTI_FPS/
│       └── RANDOM/
└── Addition/
    ├── 125%/         # Add to 125% of original
    │   ├── kNN/
    │   └── DUPLICATE/
    └── 150%/         # Add to 150% of original
        ├── kNN/
        └── DUPLICATE/

Each dataset folder contains:
- frame_000.csv to frame_0XX.csv (all intermediate steps)
- final_topo_opt.csv (topology optimized)
- final_stat_opt.csv (statistical optimized)
- final_density_opt.csv (density optimized)
```

## Methods Implemented

### Removal Methods

1. **FPS (Farthest Point Sampling)**
   - Keeps points that maximize diversity
   - Iteratively keeps point farthest from already selected points
   - Same as original implementation

2. **ANTI_FPS (Opposite of FPS)**
   - Removes clustered points, keeps outliers
   - Iteratively removes point closest to its nearest neighbor
   - Produces sparse, spread-out distributions

3. **RANDOM**
   - Randomly removes points
   - Each point has equal probability of removal
   - Baseline for comparison

### Addition Methods

1. **kNN (k-Nearest Neighbors Centroid)**
   - Randomly selects a point
   - Finds its k nearest neighbors (k=5)
   - Adds new point at centroid of neighbors
   - Same as original implementation

2. **DUPLICATE**
   - Randomly selects a point
   - Duplicates it at exact same position
   - NO perturbation during intermediate frames
   - At final stage: optimizes ALL points together
   - Experimental: allows testing alternative perturbation strategies

## Usage

### Run Single Dataset

```bash
python run_all_methods.py dino
```

This runs ALL methods (6 removal + 4 addition = 10 methods) for the dino dataset.

### Run All Datasets

```bash
python run_all_methods.py
```

This runs all methods on all 17 datasets:
- dino, star, bullseye, circle, dots, down_parab
- h_lines, high_lines, rando, random, slant_down, slant_up
- slant, big_slant, v_lines, wide_lines, x

### Smart Skipping

The batch runner automatically skips already-processed datasets if:
- Frame CSV files exist
- All 3 optimization CSV files exist

To force re-run, modify `skip_existing=False` in the code.

## File Outputs

### Example: dino dataset with FPS 50%

Location: `Result_New/Removal/50%/FPS/dino/`

Files:
```
frame_000.csv     # 142 points (original)
frame_001.csv     # 141 points
frame_002.csv     # 140 points
...
frame_071.csv     # 71 points (50% of original)
final_topo_opt.csv       # 71 points (topology optimized)
final_stat_opt.csv       # 71 points (statistical optimized)
final_density_opt.csv    # 71 points (density optimized)
```

### CSV Format

All CSV files have the same format:
```csv
x,y
54.26,97.18
51.67,96.03
...
```

## Implementation Details

### Base Class: `PointManipulator`

All methods inherit from this base class which provides:
- Frame generation loop
- CSV saving
- Final frame optimization
- Progress tracking

### Method-Specific Classes

- `FPSRemover` (removal_methods.py)
- `AntiFPSRemover` (removal_methods.py)
- `RandomRemover` (removal_methods.py)
- `kNNAdder` (addition_methods.py)
- `DuplicationAdder` (addition_methods.py)

Each class only implements `manipulate_step()` method defining:
- How to select point to remove (removal)
- How to generate new point (addition)

### Optimization

Uses existing `Perturbator` class with:
- Perturbation strength: 0.5 (very gentle)
- Max iterations: 300 attempts
- Three error types:
  - Topological (H0/H1 persistence)
  - Statistical (mean, std, correlation)
  - Density (grid-based L2 distance)

## Reproducibility

- All methods use `random_seed=42` for reproducibility
- Same random seed across all datasets
- Results should be identical across runs

## Processing Time Estimate

For a single dataset:
- Frame generation: ~5-10 seconds
- Optimization (3 strategies): ~30-60 seconds
- Total per method: ~40-70 seconds
- Total per dataset (10 methods): ~7-12 minutes

For all 17 datasets:
- Estimated total: ~2-3 hours

## Next Steps

After data generation is complete:
1. Determine appropriate display sizes for visualization
2. Create visualization scripts for the new structure
3. Analyze results across methods and percentages
4. Compare effectiveness of different strategies

## Notes

- **Old Results**: Previous results are in `Result/` or `Result_Archive_*/` folders
- **CSV Only**: This implementation focuses on data generation, not visualization
- **Modular Design**: Easy to add new methods by extending `PointManipulator`
- **Future Extensions**: Can add more percentages (e.g., 75%, 175%) or methods easily
