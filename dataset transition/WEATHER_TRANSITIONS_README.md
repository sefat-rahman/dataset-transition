# Weather Year-to-Year Transitions

This document describes the weather dataset year-to-year statistical transition pipeline.

## Overview

Creates smooth statistical transitions between consecutive years of weather data, preserving:
- **Mean Temperature** (mean_x)
- **Mean Humidity** (mean_y)
- **Standard Deviation Temperature** (std_x)
- **Standard Deviation Humidity** (std_y)
- **Correlation** between Temperature and Humidity

## Data

- **Location**: `Weather Data/` folder
- **Files**: `weatherHistory_YYYY_200_samples.csv` (where YYYY = year)
- **Available years**: 2006-2016 (11 years)
- **Samples per year**: 200
- **Attributes used**: Temperature (C) and Humidity

## Usage

### Basic Usage (All consecutive years)

```bash
python generate_weather_year_transitions.py
```

This will process all available consecutive year pairs:
- 2006 → 2007
- 2007 → 2008
- 2008 → 2009
- ... (up to 2015 → 2016)

### Specify Year Range

```bash
# Process only 2006-2010
python generate_weather_year_transitions.py --start-year 2006 --end-year 2010
```

### Specify Specific Years

```bash
# Process only these specific transitions: 2006→2007, 2007→2008
python generate_weather_year_transitions.py --years 2006 2007 2008
```

### Customize Parameters

```bash
# More frames for smoother transition
python generate_weather_year_transitions.py --n-frames 100

# Adjust perturbation parameters
python generate_weather_year_transitions.py --max-strength 15 --n-attempts 100

# Custom output directory
python generate_weather_year_transitions.py --output-dir "Results/my_weather_test"
```

### All Options

```bash
python generate_weather_year_transitions.py \
    --n-frames 50 \           # Number of frames per transition
    --max-strength 10 \       # Maximum perturbation strength
    --n-attempts 50 \         # Attempts per strength level
    --threshold 0.01 \        # Early stopping threshold
    --start-year 2006 \       # Start from this year
    --end-year 2010 \         # End at this year
    --output-dir "Results/weather_transitions"
```

## Output Structure

```
Results/weather_transitions/
├── 2006_to_2007/
│   ├── baseline/
│   │   ├── frames/          # Pure interpolation frames
│   │   ├── plots/           # Visualizations
│   │   └── frame_*.csv      # CSV data
│   └── perturbed/
│       ├── frames/          # Statistically perturbed frames
│       ├── plots/           # Visualizations + progression plots
│       │   ├── distance_progression.png
│       │   ├── mean_x_progression.png
│       │   ├── mean_y_progression.png
│       │   ├── std_x_progression.png
│       │   ├── std_y_progression.png
│       │   └── correlation_progression.png
│       ├── metrics/
│       │   ├── stat_error.csv       # Distance metrics per frame
│       │   └── feature_values.csv   # Statistical features per frame
│       └── frame_*.csv              # CSV data
├── 2007_to_2008/
│   └── ... (same structure)
├── 2008_to_2009/
│   └── ... (same structure)
└── ...
```

## Output Files Explained

### `stat_error.csv`
Tracks statistical distance from initial state for each frame:
- `ideal_target_distance`: Expected distance at this frame
- `pure_interpolation_distance`: Distance without perturbation
- `perturbed_distance`: Distance after statistical perturbation
- `strength_used`: Perturbation strength applied
- Deviation metrics comparing pure vs perturbed approaches

### `feature_values.csv`
Records all 5 statistical features for each frame:
- `mean_x`, `mean_y`: Temperature and Humidity means
- `std_x`, `std_y`: Temperature and Humidity standard deviations
- `correlation`: Correlation between Temperature and Humidity
- Includes both 'pure' (baseline) and 'perturbed' values

### Plots
- `distance_progression.png`: Shows how statistical distance evolves
- Individual feature plots: Shows each statistic's progression over frames

## Technical Details

### Pipeline Steps

1. **Load Data**: Load weather data for consecutive years
2. **Match Points**: Use Hungarian algorithm to match 200 samples between years
3. **Interpolate**: Create baseline linear interpolation
4. **Perturb**: Apply statistical perturbation to maintain statistics
5. **Save Results**: Export frames, metrics, and visualizations

### Statistical Distance

Uses a weighted Euclidean distance in 5D feature space:
```
distance = sqrt(Σ weight_i * (feature_i - target_i)²)
```

Where features are: mean_x, mean_y, std_x, std_y, correlation

### Algorithm

The script uses **sequential statistical perturbation**:
- For each frame, calculates ideal target statistics
- Attempts to perturb points to move closer to target
- Uses adaptive strength (increases if stuck)
- Preserves visual smoothness while improving statistics

## Code Reuse

This script reuses existing infrastructure:
- `core.data_structures`: ScatterPlot, DataPoint
- `matching.matcher`: HungarianMatcher
- `interpolation.interpolator`: Interpolator
- `perturbation.statistical`: StatisticalPerturbation
- `perturbation.recorder`: PerturbationRecorder

## Future Work

Currently creates **separate** transitions. Future enhancements:
- Combine all transitions into one continuous sequence
- Adaptive frame count based on year-to-year distance
- Multi-year interpolation (e.g., 2006 → 2008 directly)
- Additional statistical features

## Troubleshooting

### Column Names
The script automatically detects temperature and humidity columns (case-insensitive).
If detection fails, it will show available columns.

### Missing Years
Use `--years` or `--start-year`/`--end-year` to specify available years only.

### Memory Issues
Reduce `--n-frames` or process fewer years at once.

## Examples

```bash
# Quick test with just 2 years
python generate_weather_year_transitions.py --years 2006 2007

# High-quality output
python generate_weather_year_transitions.py --n-frames 100 --n-attempts 100

# Specific range for paper figure
python generate_weather_year_transitions.py --start-year 2006 --end-year 2010 --n-frames 50
```
