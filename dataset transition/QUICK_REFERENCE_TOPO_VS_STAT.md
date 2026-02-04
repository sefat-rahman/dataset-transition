# Quick Reference: Topological vs Statistical Transitions

## Overview
This project now supports two types of smooth transitions:
1. **Topological Transitions** - For existing datasets (dino, bullseye, etc.)
2. **Statistical Transitions** - For breast cancer dataset

Both use the **same sequential perturbation framework** with linear progression.

## 1. Topological Transitions (Existing Datasets)

### Features Tracked
- **H0 Wasserstein** - Connected components (Wasserstein distance)
- **H0 Bottleneck** - Connected components (Bottleneck distance)
- **H1 Wasserstein** - Loops (Wasserstein distance)
- **H1 Bottleneck** - Loops (Bottleneck distance)

### Usage
```bash
python generate_topo_perturbation.py <initial> <final> [options]
```

### Examples
```bash
# Dino to bullseye (equal cardinality)
python generate_topo_perturbation.py dino bullseye

# Dino to slant (split scenario)
python generate_topo_perturbation.py dino slant --n-frames 50 --split-step 40

# Slant to dino (merge scenario)
python generate_topo_perturbation.py slant dino --n-frames 50 --merge-step 15
```

### Output
```
Results/<initial>_to_<final>/topological/
├── baseline/                  # Pure interpolation
│   ├── frames/
│   └── frames_csv/
├── H0_wasserstein/            # 4 topological variants
├── H0_bottleneck/
├── H1_wasserstein/
└── H1_bottleneck/
    ├── frames/
    ├── frames_csv/
    ├── metrics/
    │   └── topo_error.csv
    └── plots/
        └── distance_progression.png
```

## 2. Statistical Transitions (Breast Cancer)

### Features Tracked
- **mean_x** - Mean of X coordinate
- **mean_y** - Mean of Y coordinate
- **std_x** - Standard deviation of X
- **std_y** - Standard deviation of Y
- **correlation** - Correlation coefficient

### Dataset
- **Source**: radius_mean vs texture_mean
- **Target**: radius_worst vs texture_worst
- **Samples**: 569 patients

### Usage
```bash
python generate_stat_perturbation_breast_cancer.py [options]
```

### Examples
```bash
# Default (50 frames)
python generate_stat_perturbation_breast_cancer.py

# Custom parameters
python generate_stat_perturbation_breast_cancer.py --n-frames 100 --max-strength 15
```

### Output
```
Results/breast_cancer_statistical/
├── baseline/                  # Pure interpolation
│   ├── frames/
│   └── frames_csv/
└── perturbed/                 # After statistical perturbation
    ├── frames/
    ├── frames_csv/
    ├── metrics/
    │   ├── stat_error.csv
    │   └── feature_values.csv
    └── plots/
        ├── distance_progression.png
        ├── mean_x_progression.png
        ├── mean_y_progression.png
        ├── std_x_progression.png
        ├── std_y_progression.png
        └── correlation_progression.png
```

## Common Options

| Option | Description | Default | Applies To |
|--------|-------------|---------|------------|
| `--n-frames` | Number of transition frames | 50 | Both |
| `--max-strength` | Maximum perturbation strength | 10 | Both |
| `--n-attempts` | Random attempts per strength | 50 | Both |
| `--threshold` | Early stop threshold | 0.01 | Both |
| `--output-dir` | Custom output directory | Auto | Both |
| `--merge-step` | Merge operation frame | 15 | Topo only |
| `--split-step` | Split operation frame | 40 | Topo only |

## Sequential Perturbation Framework

Both topological and statistical transitions use the same approach:

### Strategy
1. **Frame 0**: Exact initial state
2. **Frame 1-N**: 
   - Interpolate from previous **perturbed** frame → final
   - Perturb to match ideal linear distance from initial
   - Use perturbed frame for next iteration
3. **Frame N**: Exact final state

### Error Metric
```
Error = |ideal_distance - actual_distance_from_initial|
```

Where `ideal_distance` follows linear progression:
```
ideal_distance(frame_i) = (i / n_frames) × total_distance
```

### Benefits
✅ Smooth transitions  
✅ Linear progression guaranteed  
✅ Each frame builds on previous  
✅ Consistent framework across types  

## Comparison Table

| Aspect | Topological | Statistical |
|--------|-------------|-------------|
| **Datasets** | dino, bullseye, slant, etc. | Breast cancer |
| **Features** | 4 (H0/H1 × W/B) | 5 (means, stds, corr) |
| **Metric Type** | Persistence diagrams | Summary statistics |
| **Variants** | 4 separate runs | 1 run (all features) |
| **Cardinality** | Equal, merge, split | Equal only |
| **Framework** | Sequential perturbation | Sequential perturbation |
| **Output Files** | 1 topo_error.csv | 2 CSVs (error + features) |
| **Plots** | 1 per variant | 6 total (1 distance + 5 features) |

## Performance Metrics

### Topological Example (Dino → Bullseye)
```
H0 Wasserstein:
  Pure interpolation avg deviation: 0.0823
  Perturbed avg deviation: 0.0154
  Improvement: 81.3%
```

### Statistical Example (Breast Cancer)
```
Statistical Distance:
  Pure interpolation avg deviation: 0.0667
  Perturbed avg deviation: 0.0027
  Improvement: 96.0%
```

## File Structure

```
dataset transition/
├── generate_topo_perturbation.py          # Topological pipeline
├── generate_stat_perturbation_breast_cancer.py  # Statistical pipeline
├── perturbation/
│   ├── topological.py                     # Topological perturbation class
│   ├── statistical.py                     # Statistical perturbation class
│   ├── engine.py                          # Common perturbation engine
│   └── recorder.py                        # Result saving/plotting
├── constraints/
│   └── calculators.py                     # Statistical & topological metrics
├── data/                                  # Existing datasets (CSV)
├── Dataset/
│   └── breast_cancer_wisconsin.csv        # Breast cancer data
└── Results/                               # All outputs
    ├── <initial>_to_<final>/topological/
    └── breast_cancer_statistical/
```

## Workflow Recommendations

### For Existing Datasets (Same Stats Different Shapes)
Use **topological transitions** to create animations showing how persistence diagrams change smoothly.

### For New Datasets (Different Stats)
Use **statistical transitions** to show how summary statistics evolve smoothly between feature sets.

### For Analysis
1. Generate transitions using appropriate script
2. Check `plots/` for visualizations
3. Analyze `metrics/*.csv` for quantitative results
4. Use `frames/` for animations or presentations

## Tips

1. **Start with default parameters** - They work well for most cases
2. **Check pure interpolation first** - Compare baseline vs perturbed
3. **Adjust strength if needed** - Increase max-strength if improvement is low
4. **Use more frames for smoother transitions** - 100+ for presentations
5. **Check CSV metrics** - Quantitative validation of improvement

## Next Steps

To extend this framework:
1. Add more datasets to `Dataset/` folder
2. Create custom data loaders (see `load_breast_cancer_data()` example)
3. Modify feature sets in `compute_statistical_distance()`
4. Adjust visualization styles in `perturbation/recorder.py`

---

**Last Updated**: November 12, 2025  
**Framework Version**: Sequential Perturbation v2.0  
**Supported Transitions**: Topological (4 variants) + Statistical (5 features)
