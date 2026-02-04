# Statistical Perturbation for Breast Cancer Dataset - Implementation Summary

## Overview
Successfully implemented a statistical perturbation framework that **mimics the topological transition approach** for the breast cancer dataset. The implementation creates smooth transitions between two feature sets while maintaining linear progression of 5 statistical properties.

## Dataset Transition
- **Source (Initial)**: radius_mean vs texture_mean
- **Target (Final)**: radius_worst vs texture_worst  
- **Dataset**: Breast Cancer Wisconsin (569 samples)
- **Scenario**: Equal cardinality (same patients, different features)

## Statistical Features Tracked (5 Total)
1. **mean_x** - Mean of X coordinate
2. **mean_y** - Mean of Y coordinate  
3. **std_x** - Standard deviation of X
4. **std_y** - Standard deviation of Y
5. **correlation** - Correlation between X and Y

## Implementation Details

### 1. Modified `perturbation/statistical.py`
Updated the `StatisticalPerturbation` class to use **sequential perturbation** approach (matching the topological framework):

#### Key Changes:
- **Added `compute_statistical_distance()` method**: Computes normalized distance between metrics using all 5 features
- **Modified `perturb_single_frame()` method**: Now perturbs to match target distance from initial (like topology), not target metrics directly
- **Added `process_sequential_perturbation()` method**: Main method that mimics topological approach
  - Generates pure interpolation baseline
  - For each frame: interpolates from previous PERTURBED frame → final
  - Perturbs to match ideal linear distance from initial
  - Uses perturbed frame as input for next iteration

#### Sequential Strategy:
```
Frame 0: Initial (exact)
Frame 1: Interpolate from frame 0 → final → Perturb to match ideal distance
Frame 2: Interpolate from perturbed frame 1 → final → Perturb to match ideal distance
...
Frame N: Final (exact)
```

This ensures smooth transitions where each frame builds on the previous one.

### 2. Created `generate_stat_perturbation_breast_cancer.py`
New script following the structure of `generate_topo_perturbation.py`:

#### Features:
- Loads breast cancer CSV from `Dataset/` folder
- Extracts radius_mean/texture_mean as initial scatter plot
- Extracts radius_worst/texture_worst as final scatter plot
- Creates Hungarian matcher (equal cardinality)
- Runs sequential statistical perturbation
- Saves comprehensive results:
  - **Baseline frames** (pure interpolation)
  - **Perturbed frames** (after perturbation)
  - **Metrics CSV** (distance progression, deviations)
  - **Feature values CSV** (all 5 features per frame)
  - **Plots** (distance progression + 5 individual feature plots)

### 3. Constraint Calculator
Verified that `constraints/calculators.py` → `StatisticalConstraint` already returns all 5 required features:
- ✓ mean_x, mean_y
- ✓ std_x, std_y
- ✓ correlation

## Results

### Test Run (50 frames)
```
Total statistical distance (initial → final): 1.0000
Ideal linear progression (avg): 0.5000

Pure interpolation:
  Avg distance from initial: 0.4395
  Avg absolute deviation: 0.0667

Perturbed:
  Avg distance from initial: 0.5027
  Avg absolute deviation: 0.0027

Improvement in deviation from ideal: +0.0640 (+96.0%)
Avg strength: 0.49
```

### Output Structure
```
Results/breast_cancer_statistical/
├── baseline/
│   ├── frames/              # PNG visualizations (51 frames)
│   └── frames_csv/          # CSV point data (51 frames)
└── perturbed/
    ├── frames/              # PNG visualizations (51 frames)
    ├── frames_csv/          # CSV point data (51 frames)
    ├── metrics/
    │   ├── stat_error.csv          # Distance progression metrics
    │   └── feature_values.csv      # Detailed feature values per frame
    └── plots/
        ├── distance_progression.png    # Overall distance plot
        ├── mean_x_progression.png      # Individual feature plots
        ├── mean_y_progression.png
        ├── std_x_progression.png
        ├── std_y_progression.png
        └── correlation_progression.png
```

## Usage

### Basic Usage
```bash
python generate_stat_perturbation_breast_cancer.py
```

### With Options
```bash
python generate_stat_perturbation_breast_cancer.py --n-frames 50 --max-strength 10 --n-attempts 50
```

### Arguments
- `--n-frames`: Number of transition frames (default: 50)
- `--max-strength`: Maximum perturbation strength (default: 10)
- `--n-attempts`: Attempts per strength level (default: 50)
- `--threshold`: Early stop threshold (default: 0.01)
- `--output-dir`: Custom output directory (default: Results/breast_cancer_statistical)

## Key Advantages

1. **Mimics Topological Framework**: Uses same sequential perturbation logic as successful topology transitions
2. **Linear Progression**: Ensures smooth linear distance progression from initial to final
3. **Multiple Features**: Tracks 5 statistical properties simultaneously
4. **Comprehensive Output**: Generates visualizations and CSV data for analysis
5. **Reusable**: Can be adapted for other datasets by modifying data loader

## Differences from Previous Statistical Approach

| Aspect | Old Approach | New Approach (Current) |
|--------|-------------|------------------------|
| Target | Match target metrics directly | Match target distance from initial |
| Error Metric | Normalized difference from target | Distance from initial frame |
| Progression | Not guaranteed linear | Linear progression enforced |
| Sequential | Limited | Full sequential (each frame builds on previous) |
| Framework | Custom logic | Mimics topological approach |

## Files Modified/Created

### Created:
- `generate_stat_perturbation_breast_cancer.py` - Main pipeline script

### Modified:
- `perturbation/statistical.py` - Updated class to use sequential approach
  - Added `compute_statistical_distance()` method
  - Modified `perturb_single_frame()` signature and logic  
  - Added `process_sequential_perturbation()` method
  - Kept old method for backwards compatibility

### Verified (No Changes Needed):
- `constraints/calculators.py` - Already returns all 5 features

## Next Steps / Future Improvements

1. **Visualization Comparison**: Create side-by-side comparison of topology vs statistics transitions
2. **Multiple Datasets**: Apply same framework to other medical datasets
3. **Feature Analysis**: Analyze which features contribute most to transition quality
4. **Integration**: Integrate into main `run.py` pipeline with other transition types
5. **Documentation**: Add to main README with examples and screenshots

## Validation

✅ Pipeline runs successfully  
✅ 96% improvement in deviation from ideal linear progression  
✅ Generates all expected output files  
✅ Creates 6 visualization plots  
✅ Saves detailed metrics in CSV format  
✅ 51 frames generated (0 to 50)  
✅ Sequential perturbation working correctly  

---

**Date**: November 12, 2025  
**Status**: ✅ Complete and Tested  
**Dataset**: Breast Cancer Wisconsin (569 samples)  
**Transition**: radius_mean/texture_mean → radius_worst/texture_worst
