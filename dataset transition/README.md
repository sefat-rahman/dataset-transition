# Dataset Transition with Constraint Preservation# Dataset Transition - Clean Structure# Scatter Plot Transition Pipeline



Smooth transitions between scatter plot datasets while preserving statistical, topological, or density properties through adaptive perturbation.



## Quick Start## OverviewA Python framework for morphing between scatter plot datasets with topological and statistical analysis.



```bashThis project generates smooth transitions between scatter plot datasets with constraint preservation (statistical, topological, density).

# Statistical perturbation (default)

python run.py dino bullseye --frames 50## Features



# With CSV frame export## Main Scripts

python run.py dino slant --frames 50 --save-csv

- **Hungarian Matching**: Optimal one-to-one point correspondence

# Different scenarios

python run.py slant dino --frames 50  # Merge scenario### 1. Statistical Perturbation- **Linear Interpolation**: Smooth transitions between states

```

```bash- **Topological Analysis**: Persistent homology (H0, H1) using Ripser

## The Pipeline

python generate_stat_perturbation.py <initial> <final> [options]- **Statistical Metrics**: Mean, median, correlation, density

### 1. Dataset Matching

**Input**: Source dataset (N points) → Target dataset (M points)```- **Comprehensive Visualization**: Frame-by-frame scatter plots with persistence diagrams



**Three scenarios**:**Purpose**: Generate statistically smooth transitions  - **Distance Charts**: Bottleneck and Wasserstein distances across transitions

- **Equal** (N = M): One-to-one matching using Hungarian algorithm

- **Split** (N < M): Source points split into multiple target points**Metrics**: Mean X/Y, Std Dev X/Y, Correlation  

- **Merge** (N > M): Multiple source points merge into fewer targets

**Output**: `Results/{initial}_to_{final}/stat/`## Installation

### 2. Interpolation

Linear interpolation between matched points generates intermediate frames.



**Problem**: Basic interpolation doesn't guarantee smooth constraint preservation.**Examples**:```bash



### 3. Perturbation```bashpip install -r requirements.txt

Random perturbations with adaptive strength improve constraint preservation.

python generate_stat_perturbation.py dino bullseye --n-frames 50```

**Strategy**:

- Test multiple strength levels (0.01 to 0.10)python generate_stat_perturbation.py dino slant --n-frames 50

- For each level, try N random perturbations

- Accept only improvementspython generate_stat_perturbation.py slant dino --n-frames 50## Usage

- Early stop when error < threshold

```

### 4. Constraint Types

### Basic Usage

#### Statistical (--constraint stat)

Preserves 5 statistical properties:### 2. Topological Perturbation

- Mean X, Mean Y

- Standard Deviation X, Y  ```bash```bash

- Correlation

python generate_topo_perturbation.py <initial> <final> [options]python main.py

**Error calculation options** (easily modifiable in code):

1. Max normalized error across all 5 metrics``````

2. Independent optimization per metric

3. Combined weighted average**Purpose**: Generate topologically smooth transitions using incremental perturbation  



#### Topological (--constraint topo)**Metrics**: H0/H1 Wasserstein, H0/H1 Bottleneck  This will run the default transition from `dino.csv` to `bullseye.csv`.

*Coming soon*: Preserves persistence diagrams (H0, H1)

**Strategy**: Incremental - each perturbed frame becomes new starting point  

#### Density (--constraint density)

*Coming soon*: Preserves point density distributions**Output**: `Results/{initial}_to_{final}/topological/`### Custom Datasets



## Project Structure  - `baseline/` - Interpolation only



```  - `H0_wasserstein/` - H0 Wasserstein perturbation```bash

dataset transition/

├── run.py                     # Main entry point (USE THIS)  - `H0_bottleneck/` - H0 Bottleneck perturbationpython main.py data/initial.csv data/final.csv output/custom_transition

├── requirements.txt          # Dependencies

│  - `H1_wasserstein/` - H1 Wasserstein perturbation```

├── core/                     # Data structures

│   ├── data_structures.py   # ScatterPlot, DataPoint  - `H1_bottleneck/` - H1 Bottleneck perturbation

│   └── __init__.py

│### Programmatic Usage

├── matching/                 # Point matching

│   ├── matcher.py           # HungarianMatcher (equal)**Examples**:

│   ├── split_matcher.py     # SplitMatcher (N < M)

│   ├── cluster_matcher.py   # ClusterMatcher (N > M)```bash```python

│   └── __init__.py

│python generate_topo_perturbation.py dino bullseye --n-frames 50from main import TransitionPipeline

├── interpolation/            # Frame generation

│   ├── interpolator.py      # Basic interpolationpython generate_topo_perturbation.py dino slant --n-frames 50

│   ├── split_interpolator.py

│   ├── merge_interpolator.pypython generate_topo_perturbation.py slant dino --n-frames 50pipeline = TransitionPipeline(

│   └── __init__.py

│```    initial_csv="data/dino.csv",

├── perturbation/             # Perturbation engines

│   ├── engine.py            # Random perturbation core    final_csv="data/bullseye.csv",

│   ├── statistical.py       # Statistical optimization

│   ├── topological.py       # Topological optimization## Perturbation Strategies    output_dir="output/my_transition",

│   ├── recorder.py          # Results recording

│   └── __init__.py    n_frames=50

│

├── constraints/              # Constraint calculators### Statistical Perturbation)

│   ├── calculators.py       # Stat, Topo, Density metrics

│   └── __init__.py- **Approach**: Adaptive strength (1-10 levels)pipeline.run()

│

├── data/                     # Input datasets- **Method**: 50 random attempts per strength level```

│   ├── dino.csv

│   ├── bullseye.csv- **Acceptance**: Only improvements accepted

│   ├── slant.csv

│   └── ...- **Early stopping**: If error < 0.01## Project Structure

│

├── Results/                  # Output (auto-generated)

│   └── <source>_to_<target>/

│       └── <constraint>/### Topological Perturbation (Incremental)```

│           ├── metrics/      # Error CSVs

│           ├── plots/        # Comparison plots- **Approach**: Incremental re-interpolation.

│           ├── frames/       # PNG visualizations

│           ├── frames_csv/   # Point data (optional)- **Method**: ├── core/                   # Core data structures

│           └── summary.txt

│  1. Frame 0 → Interpolate 50 frames → Perturb frame 1│   └── data_structures.py  # DataPoint, ScatterPlot classes

├── old_scripts/              # Archived legacy scripts

├── archive/                  # Archived docs and tests  2. Frame 1 (perturbed) → Interpolate 49 frames → Perturb frame 2├── matching/               # Point matching algorithms

└── visualization/            # Visualization utilities

```  3. Continue...│   └── matcher.py          # HungarianMatcher, PointMapping



## Usage- **Advantage**: Each perturbation builds on previous, smoother transitions├── interpolation/          # Frame generation



### Basic Usage│   └── interpolator.py     # Interpolator, TransitionFrame

```bash

python run.py <source> <target> [options]## Quick Start├── constraints/            # Constraint calculators

```

│   └── calculators.py      # Statistical, Topological, Density

### Options

```Run all scenarios for topological perturbation:├── visualization/          # Visualization tools

Required:

  source              Source dataset name```bash│   └── visualizer.py       # Visualizer class

  target              Target dataset name

python generate_topo_perturbation.py dino bullseye --n-frames 50├── data/                   # Input CSV datasets

Constraint:

  --constraint        Type: stat, topo, density (default: stat)python generate_topo_perturbation.py dino slant --n-frames 50├── main.py                 # Main pipeline



Frames:python generate_topo_perturbation.py slant dino --n-frames 50└── requirements.txt        # Dependencies

  --frames           Number of intermediate frames (default: 50)

  ``````

Perturbation:

  --strength         Max perturbation strength 1-10 (default: 10)

  --attempts         Random attempts per strength (default: 50)## Output

  --threshold        Early stopping threshold (default: 0.01)

The pipeline generates:

Matching (for merge/split):

  --merge-step       Frame where merge occurs (default: 15)1. **Frame Visualizations** (`output/frames/`): Combined scatter plot + persistence diagrams + statistics

  --split-step       Frame where split occurs (default: 40)2. **Distance Charts**: Four line charts for topological distances:

   - `bottleneck_h0_distance.png`

Output:   - `bottleneck_h1_distance.png`

  --output           Custom output directory   - `wasserstein_h0_distance.png`

  --save-csv         Save frame data as CSV files   - `wasserstein_h1_distance.png`

```

## Current Implementation Status

### Examples

✅ **Phase 1**: Core data structures  

**Equal cardinality** (dino → bullseye, both 142 points):✅ **Phase 2**: Hungarian matching (equal cardinality)  

```bash✅ **Phase 3**: Linear interpolation  

python run.py dino bullseye --frames 50 --save-csv✅ **Phase 4-6**: Constraint calculations (stats, topology, density)  

```✅ **Phase 7-8**: Visualization system  



**Split scenario** (dino 142 → slant 173):### Planned Features

```bash

python run.py dino slant --frames 50 --split-step 40- Merge operations (initial > final)

```- Split operations (initial < final)

- Perturbation system for smooth transitions

**Merge scenario** (slant 173 → dino 142):- Mixed mapping scenarios

```bash- Evaluation framework

python run.py slant dino --frames 50 --merge-step 15

```## Requirements



**Custom parameters**:- Python 3.7+

```bash- See `requirements.txt` for package dependencies

python run.py dino bullseye --frames 100 --strength 5 --attempts 30
```

## Output Structure

Each run creates:

```
Results/<source>_to_<target>/<constraint>/
├── metrics/
│   ├── stat_error.csv          # Overall errors per frame
│   └── error_breakdown.csv     # Component-wise errors
├── plots/
│   ├── mean_x_comparison.png
│   ├── mean_y_comparison.png
│   ├── std_x_comparison.png
│   ├── std_y_comparison.png
│   └── correlation_comparison.png
├── frames/
│   ├── frame_000.png           # Visualizations
│   ├── frame_001.png
│   └── ...
├── frames_csv/ (if --save-csv)
│   ├── frame_000_interp.csv    # Interpolation data
│   ├── frame_000_perturb.csv   # Perturbed data
│   └── ...
└── summary.txt                 # Text report
```

## Modifying Error Calculation

The statistical error calculation is in `perturbation/statistical.py` and `perturbation/engine.py`:

**Current approach** (threshold-based normalization):
```python
# In engine.py: compute_normalized_stat_error()
for each metric in [mean_x, mean_y, std_x, std_y, correlation]:
    range = |final_value - initial_value|
    error = |current - target|
    
    if range > 0.1:
        normalized_error = error / range
    else:
        normalized_error = error  # absolute
    
overall_error = mean([normalized_error_1, ..., normalized_error_5])
```

**To change to max error**:
Edit line in `engine.py`:
```python
# Change from:
return np.mean(errors)

# To:
return np.max(errors)
```

**To optimize each metric independently**:
Modify `statistical.py` to run 5 separate perturbation passes, one per metric.

## Dependencies

```
numpy
pandas
matplotlib
scipy
scikit-learn
ripser          # For topological persistence
persim          # For persistence distances
tqdm            # Progress bars
```

Install:
```bash
pip install -r requirements.txt
```

## Key Concepts

### Adaptive Strength
Perturbation strength increases from 0.01 to 0.10 in 10 levels. For each level, the algorithm tries N random perturbations and keeps the best result.

### Early Stopping
If error drops below threshold (default 0.01), perturbation stops to save computation.

### Incremental Perturbation
(For topological, not yet in unified script): Each perturbed frame becomes the new starting point, creating smoother transitions.

### Normalized Error
Divides absolute error by metric range to make different metrics comparable. Uses threshold (0.1) to avoid amplifying tiny errors when values are nearly identical.

## Typical Results

**Equal cardinality**: ~15-20% improvement  
**Split/Merge**: ~5-7% improvement

Improvement = (interpolation_error - perturbed_error) / interpolation_error

## Troubleshooting

**Error: Dataset not found**
- Ensure CSV files are in `data/` directory
- Check filename matches (case-sensitive)

**Slow execution**
- Reduce `--attempts` (try 20-30)
- Reduce `--strength` (try 5)
- Reduce `--frames` for testing

**Out of memory**
- Process fewer frames at once
- Reduce number of perturbation attempts

## Future Work

- [ ] Topological perturbation in unified script
- [ ] Density perturbation
- [ ] Combined multi-constraint optimization
- [ ] GPU acceleration for large datasets
- [ ] Interactive visualization

## Citation

If you use this code, please cite:
```
[Your paper citation here]
```
