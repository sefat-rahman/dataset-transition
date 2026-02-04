# Point Reduction with Display Size Reduction# Scatterplot Animation System



**Clean, modular implementation for reducing point count and display size while tracking statistical and topological errors.**A modular system for creating smooth scatterplot animations that transition between different display sizes while preserving topological, statistical, and density properties.



## Overview## Current Status: Phase 2 Complete ✅



This project implements three strategies for progressively reducing dataset points:- ✅ **Phase 1:** Statistical error analysis and visualization

1. **FPS Only** - Remove points using Farthest Point Sampling, no optimization- ✅ **Phase 2:** Topological error analysis with persistent homology

2. **FPS + Topological Optimization** - Remove with FPS, then optimize to minimize topological error- 🚧 **Phase 3:** Density preservation metrics (planned)

3. **FPS + Statistical Optimization** - Remove with FPS, then optimize to minimize statistical error- 🚧 **Phase 4:** Optimization algorithms (planned)

- 🚧 **Phase 5:** Animation system (planned)

All strategies gradually reduce both the number of points (142 → 71) and the display size (8" → 4" width) over 71 frames.

## Quick Start

## Quick Start

```bash

```bash# Install dependencies

# Run frame generation (currently set to test mode with 'dino' dataset)pip install -r requirements.txt

python generate_frames.py

```# Run Phase 1 tests (statistical analysis)

python test_phase1.py

Frames will be saved to: `Result/{STRATEGY_NAME}/{dataset_name}/`

# Run Phase 2 tests (topological analysis)

## Core Filespython test_phase2.py

```

### Main Entry Point

- **`generate_frames.py`** - Main orchestrator for frame generation## Phase 1: Statistical Foundation

  - `FrameGenerator` class - Manages the entire frame generation lifecycle

  - Handles visualization, error tracking, and file output### Components

  - Currently configured for single dataset testing (see `main()` function)

#### 1. ScatterplotData (`scatterplot_data.py`)

### Strategy ImplementationCore data management class that:

- **`reduction_strategy.py`** - Enum defining the three reduction strategies- Loads datasets from CSV files or numpy arrays

  - `FPS_ONLY` - Strategy 1: No optimization- Stores original data immutably

  - `FPS_TOPO_OPT` - Strategy 2: Optimize topology  - Maintains current state (mutable points)

  - `FPS_STAT_OPT` - Strategy 3: Optimize statistics- Calculates statistical properties:

  - Mean (x, y)

- **`point_reducer.py`** - Implementation of all reduction strategies  - Standard deviation (x, y)

  - `PointReducer` - Abstract base class  - Pearson correlation coefficient

  - `FPSOnlyReducer` - Strategy 1 implementation- Provides bounds calculation for visualization

  - `FPSTopoOptReducer` - Strategy 2 implementation

  - `FPSStatOptReducer` - Strategy 3 implementation**Usage:**

```python

### Core Componentsfrom scatterplot_data import ScatterplotData

- **`point_selector.py`** - Point selection algorithms

  - FPS (Farthest Point Sampling) implementation# Load from CSV

  - Other selection strategies (NEAREST, RANDOM, etc.)data = ScatterplotData.from_csv('dataset.csv', x_col='x', y_col='y')

  

- **`perturbator.py`** - Point perturbation for optimization# Or create from numpy array

  - Random perturbation with simulated annealingimport numpy as np

  - Used by Strategy 2 and 3 for error minimizationpoints = np.random.randn(100, 2)

data = ScatterplotData(points)

- **`error_metrics.py`** - Error calculation

  - Statistical errors (mean, std, correlation)# Access statistics

  - Topological errors (persistence diagrams)print(f"Mean X: {data.mean_x}")

  - Density errorsprint(f"Correlation: {data.correlation}")

stats = data.get_stats()  # Get all stats as dictionary

### Supporting Files```

- **`scatterplot_data.py`** - Data container class

- **`selection_strategy.py`** - Enum for point selection strategies#### 2. ErrorMetrics (`error_metrics.py`)

- **`perturbation_strategy.py`** - Enum for perturbation strategiesCalculates differences between datasets:

- **`error_type.py`** - Enum for error types- Statistical errors:

- **`visualizer.py`** - Visualization utilities (if used)  - Mean differences (x, y)

  - Standard deviation differences (x, y)

## Directory Structure  - Correlation difference

- Normalized error score for overall comparison

```- Both absolute and relative error metrics

.

├── generate_frames.py          # Main entry point**Usage:**

├── reduction_strategy.py        # Strategy definitions```python

├── point_reducer.py            # Strategy implementationsfrom error_metrics import ErrorMetrics

├── point_selector.py           # FPS algorithm

├── perturbator.py              # Optimization via perturbation# Calculate errors between two datasets

├── error_metrics.py            # Error calculationserror_calc = ErrorMetrics()

├── scatterplot_data.py         # Data containererrors = error_calc.compare_datasets(original_data, transformed_data)

├── selection_strategy.py       # Selection strategy enum

├── perturbation_strategy.py    # Perturbation strategy enum# Or use statistics dictionaries directly

├── error_type.py               # Error type enumoriginal_stats = original_data.get_stats()

├── visualizer.py               # Visualization helperscurrent_stats = transformed_data.get_stats()

│errors = error_calc.calculate_all_errors(current_stats, original_stats)

├── data/                       # Input datasets (CSV files)

│   ├── dino.csv# Print formatted summary

│   ├── bullseye.csvprint(ErrorMetrics.format_error_summary(errors))

│   └── ...```

│

├── Result/                     # Output frames by strategy#### 3. Visualizer (`visualizer.py`)

│   ├── FPS_ONLY/Matplotlib-based visualization:

│   │   └── dino/- Single scatterplot with statistics overlay

│   │       ├── frame_000.png- Before/after comparison plots

│   │       ├── frame_001.png- Clean `save_frame()` method for animations

│   │       └── ...- Context manager support for resource cleanup

│   ├── FPS_TOPO_OPT/

│   └── FPS_STAT_OPT/**Usage:**

│```python

└── archive/                    # Old experimental filesfrom visualizer import Visualizer

    └── ...

```# Create visualizer

viz = Visualizer(figsize=(10, 8), dpi=100)

## Architecture

# Plot single scatterplot

```viz.plot_scatterplot(data, title="My Dataset", show_stats=True)

generate_frames.py (Main)viz.save_frame("output/frame001.png")

    ↓

FrameGenerator (Orchestrator)# Or create comparison

    ↓fig = viz.plot_comparison(data_before, data_after, errors=error_dict)

PointReducer (Strategy Pattern)viz.save_frame("output/comparison.png", fig=fig)

    ├─ FPSOnlyReducer (Strategy 1)

    ├─ FPSTopoOptReducer (Strategy 2)# Clean up

    └─ FPSStatOptReducer (Strategy 3)viz.close()

    ↓

Uses:# Or use as context manager

    ├─ PointSelector (FPS algorithm)with Visualizer() as viz:

    ├─ Perturbator (optimization)    viz.plot_scatterplot(data)

    └─ ErrorMetrics (error calculation)    viz.save_frame("output.png")

``````



## Strategy Details### Testing



### Strategy 1: FPS Only (No Optimization)Run the test script to verify all components:

- Remove points using Farthest Point Sampling

- No perturbation or optimization```bash

- Just observe and record errorspython test_phase1.py

- Fastest execution```



### Strategy 2: FPS + Topological OptimizationThis will:

1. Remove points using FPS1. Create synthetic diagonal dataset (142 points)

2. Apply random perturbation with simulated annealing2. Calculate and display statistics

3. Minimize topological error (persistence diagram distance) vs. original3. Randomly remove 40% of points

4. Keeps same point count after optimization4. Calculate error metrics

5. Generate visualization comparing before/after

### Strategy 3: FPS + Statistical Optimization6. Attempt to load and visualize existing CSV files from `data/` directory

1. Remove points using FPS

2. Apply random perturbation with simulated annealing**Output:** PNG images in `output/` directory

3. Minimize statistical error (mean, std, correlation) vs. original

4. Keeps same point count after optimization### Project Structure



## Output```

src/display size/

Each strategy generates:├── scatterplot_data.py    # Data management

- **72 frames** (`frame_000.png` to `frame_071.png`)├── error_metrics.py       # Error calculation

  - Scatterplot (shrinking from 8" to 4" width)├── visualizer.py          # Visualization

  - Persistence Diagram (fixed 4" size)├── test_phase1.py         # Test script

  - Statistics panel (original → current values)├── requirements.txt       # Dependencies

  - Changes panel (deltas from previous frame)└── README.md             # This file



- **2 summary plots**data/                      # Sample datasets (CSV files)

  - `summary_errors.png` - Error progression over frames├── dino.csv

  - `summary_statistics.png` - Statistics progression over frames├── circle.csv

├── star.csv

## Configuration└── ...

```

Edit `generate_frames.py` main() function to configure:

- Dataset to process## Installation

- Strategy to use

- Display size parameters```bash

- Point reduction parameterspip install -r requirements.txt

```

```python

generator = FrameGenerator(**Dependencies:**

    dataset_name="dino",                    # Dataset name- numpy >= 1.20.0

    strategy=ReductionStrategy.FPS_ONLY,    # Strategy- pandas >= 1.3.0

    scatter_initial_size=8.0,               # Initial width (inches)- matplotlib >= 3.4.0

    scatter_final_ratio=0.5,                # Final = 50% of initial

    panel_size=4.0,                         # Fixed panel size## Design Principles

    final_fraction=0.5,                     # Keep 50% of points

    random_seed=42                          # For reproducibility### Modularity

)Each class has a single, clear responsibility:

```- `ScatterplotData`: Data storage and statistics

- `ErrorMetrics`: Error calculation

## Batch Processing- `Visualizer`: Rendering



To process multiple datasets/strategies, modify the `main()` function in `generate_frames.py` to loop through combinations.### Immutability

Original data is protected from modification, ensuring we can always compare against the true source.

## Dependencies

### Extensibility

- numpyClean interfaces make it easy to add:

- pandas- New error metrics (topological, density-based)

- matplotlib- New visualization styles

- scikit-learn- New data sources

- ripser (for topology)- Optimization algorithms

- persim (for persistence diagrams)

- scipy### Clear API

Methods are well-documented with type hints and docstrings. Properties provide convenient access to common operations.

Install with:

```bash---

pip install -r requirements.txt

```## Phase 2: Topological Error Analysis ✅



## Notes**New in Phase 2:** Persistent homology analysis to measure shape preservation.



- Archive folder contains old experimental code and documentation### New Features

- FPS = Farthest Point Sampling (for diverse point selection)

- Topology calculations require ripser and persim packages#### Extended ErrorMetrics Class

- Display size only affects scatterplot width (panels stay fixed)- ✅ `compute_persistence_diagram()` - H0 (connected components) and H1 (loops)

- ✅ `bottleneck_distance()` - Robust topological distance metric
- ✅ `wasserstein_distance()` - Earth Mover's distance for diagrams
- ✅ `calculate_topological_errors()` - Complete topological analysis
- ✅ `compare_datasets_with_topology()` - Statistical + topological in one call

#### Extended Visualizer Class
- ✅ `plot_persistence_diagram()` - Single diagram visualization
- ✅ `plot_comparison_with_persistence()` - **4-panel layout:**
  - Top: Before/after scatterplots
  - Bottom: Before/after persistence diagrams

#### Usage Example
```python
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from visualizer import Visualizer

# Load datasets
original = ScatterplotData.from_csv('data.csv')
transformed = ScatterplotData(modified_points)

# Comprehensive analysis
error_calc = ErrorMetrics()
errors = error_calc.compare_datasets_with_topology(original, transformed)

# Print all metrics
print(ErrorMetrics.format_complete_summary(errors))

# Visualize with persistence diagrams
with Visualizer() as viz:
    fig = viz.plot_comparison_with_persistence(
        original, transformed, errors=errors
    )
    viz.save_frame('topology_comparison.png', fig=fig)
```

**See PHASE2_SUMMARY.md for detailed documentation.**

---

## Future Phases (Planned)

### Phase 3: Density Metrics
- Implement density estimation (KDE, etc.)
- Add density preservation metrics
- Measure local vs global density changes

### Phase 4: Optimization
- Point movement algorithms
- Multi-objective optimization
- Constraint satisfaction (preserve stats, topology, density)

### Phase 5: Animation System
- Frame interpolation
- Smooth transitions
- Display size adaptation
- Video export

---

## Examples

### Example 1: Load and Visualize
```python
from scatterplot_data import ScatterplotData
from visualizer import Visualizer

# Load data
data = ScatterplotData.from_csv('data/dino.csv')

# Visualize
with Visualizer() as viz:
    viz.plot_scatterplot(data, title="Datasaurus")
    viz.show()
```

### Example 2: Statistical Comparison
```python
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from visualizer import Visualizer
import numpy as np

# Load original
original = ScatterplotData.from_csv('data/circle.csv')

# Create transformed version (randomly remove 30% of points)
n = len(original.current_points)
keep_indices = np.random.choice(n, size=int(n*0.7), replace=False)
transformed_points = original.current_points[keep_indices]
transformed = ScatterplotData(transformed_points)

# Calculate errors
error_calc = ErrorMetrics()
errors = error_calc.compare_datasets(original, transformed)

# Visualize comparison
with Visualizer() as viz:
    fig = viz.plot_comparison(original, transformed, errors=errors)
    viz.save_frame('comparison.png', fig=fig)
    
print(ErrorMetrics.format_error_summary(errors))
```

### Example 3: Topological Analysis (Phase 2)
```python
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from visualizer import Visualizer

# Load datasets
original = ScatterplotData.from_csv('data/circle.csv')
# ... create modified version ...

# Complete analysis with topology
error_calc = ErrorMetrics()
errors = error_calc.compare_datasets_with_topology(original, modified)

# Print complete summary
print(ErrorMetrics.format_complete_summary(errors))

# Output includes:
# - Statistical errors (mean, std, correlation)
# - Topological errors (H0, H1 bottleneck and Wasserstein)
# - Combined error score

# 4-panel visualization
with Visualizer() as viz:
    fig = viz.plot_comparison_with_persistence(
        original, modified, errors=errors,
        title_before="Original", title_after="Modified"
    )
    viz.save_frame('topology_comparison.png', fig=fig)
```

---

## Installation

```bash
pip install -r requirements.txt
```

**Dependencies:**
- numpy >= 1.20.0
- pandas >= 1.3.0
- matplotlib >= 3.4.0
- ripser >= 0.6.0 (Phase 2)
- persim >= 0.3.0 (Phase 2)
- scikit-learn >= 1.0.0 (Phase 2)

---

## Notes

- All array indices are 0-based
- Statistics use sample standard deviation (ddof=1)
- Correlation handles edge cases (constant x or y)
- Bounds calculation includes 10% padding by default
- Figures use tight layout automatically
- Persistence diagrams computed using Vietoris-Rips complex
- Topological analysis best for datasets < 500 points

---

## Documentation

- **README.md** - This file (overview and quick start)
- **QUICKSTART.md** - Fast-track getting started guide
- **PHASE1_SUMMARY.md** - Detailed Phase 1 implementation
- **PHASE2_SUMMARY.md** - Detailed Phase 2 implementation

## License

[Your license here]

## Authors

[Your name/team here]
