# Weather Year Transitions - Implementation Summary

## What We Built

Created a new statistical transition pipeline for weather data that transitions between consecutive years.

## Key Features

### 1. **New Script: `generate_weather_year_transitions.py`**
   - Processes weather data year-to-year transitions
   - Attributes: **Temperature (C)** and **Humidity**
   - Statistical features preserved: mean_x, mean_y, std_x, std_y, correlation
   - Default: 50 frames per transition

### 2. **Flexible Year Selection**
   ```bash
   # All consecutive years (2006-2016)
   python generate_weather_year_transitions.py
   
   # Specific range
   python generate_weather_year_transitions.py --start-year 2006 --end-year 2010
   
   # Specific years only
   python generate_weather_year_transitions.py --years 2006 2007 2008
   ```

### 3. **Code Reuse**
   - Based on `generate_stat_perturbation_breast_cancer.py`
   - Reuses all existing modules:
     - `core.data_structures`
     - `matching.matcher`
     - `interpolation.interpolator`
     - `perturbation.statistical`
     - `perturbation.recorder`

### 4. **Output Organization**
   ```
   Results/weather_transitions/
   ├── 2006_to_2007/
   │   ├── baseline/         # Pure linear interpolation
   │   └── perturbed/        # Statistically adjusted
   ├── 2007_to_2008/
   ├── 2008_to_2009/
   └── ...
   ```

## Data Details

- **Location**: `Weather Data/` folder
- **Files**: 11 years (2006-2016), 200 samples each
- **Columns used**: 
  - `Temperature (C)` → X-axis
  - `Humidity` → Y-axis
- **Transitions**: Creates 10 separate transitions (2006→2007, 2007→2008, ... 2015→2016)

## Testing

Successfully tested with:
```bash
python generate_weather_year_transitions.py --years 2006 2007 --n-frames 10 --max-strength 5
```

Results verified:
- ✓ Frames created (PNG visualizations)
- ✓ CSV data saved
- ✓ Metrics recorded
- ✓ Progression plots generated

## Output Files Per Transition

### Metrics
- `stat_error.csv` - Distance metrics per frame
- `feature_values.csv` - All 5 statistical features per frame

### Visualizations
- `distance_progression.png` - Overall distance plot
- `mean_x_progression.png` - Mean temperature over frames
- `mean_y_progression.png` - Mean humidity over frames
- `std_x_progression.png` - Std dev temperature over frames
- `std_y_progression.png` - Std dev humidity over frames
- `correlation_progression.png` - Correlation over frames

### Frame Data
- `frame_XXX_interp.png/csv` - Pure interpolation frames
- `frame_XXX_perturb.png/csv` - Statistically perturbed frames

## Documentation

Created `WEATHER_TRANSITIONS_README.md` with:
- Detailed usage instructions
- All command-line options
- Output structure explanation
- Technical details
- Examples and troubleshooting

## Next Steps (Future Work)

As discussed, currently each transition is **separate**. Future enhancements could include:

1. **Combined Continuous Sequence**
   - Chain all years into one long animation (2006 → 2016)
   - Maintain consistency across year boundaries

2. **Adaptive Parameters**
   - Different frame counts based on year-to-year differences
   - Automatic strength adjustment

3. **Additional Analysis**
   - Year-to-year statistical comparison
   - Trend analysis across all years
   - Climate pattern visualization

## How to Run All Transitions

```bash
# Process all available years with default settings (50 frames each)
python generate_weather_year_transitions.py

# Higher quality (more frames)
python generate_weather_year_transitions.py --n-frames 100

# Specific range for testing
python generate_weather_year_transitions.py --start-year 2006 --end-year 2008
```

## Command Summary

| Command | Description |
|---------|-------------|
| `--n-frames 50` | Number of frames per transition |
| `--max-strength 10` | Maximum perturbation strength |
| `--n-attempts 50` | Attempts per strength level |
| `--threshold 0.01` | Early stopping threshold |
| `--start-year YYYY` | Start from this year |
| `--end-year YYYY` | End at this year |
| `--years Y1 Y2 Y3` | Process specific years only |
| `--output-dir PATH` | Custom output directory |

## File Structure

```
generate_weather_year_transitions.py  # Main script
WEATHER_TRANSITIONS_README.md         # Detailed documentation
Weather Data/                         # Input data
└── weatherHistory_YYYY_200_samples.csv
Results/weather_transitions/          # Output
└── YYYY_to_YYYY/                     # Each transition
    ├── baseline/
    └── perturbed/
```
