# Combined Metrics Visualization - Documentation

## Overview

The `visualize_combined_metrics.py` script aggregates metrics from all year-to-year transitions and creates unified plots showing the complete progression across multiple years (2006 → 2016).

## Problem Solved

**Before:** Individual plots for each transition (2006→2007, 2007→2008, etc.) were scattered across different folders, making it hard to see the overall progression.

**After:** All transitions combined into single continuous plots showing the complete journey from 2006 to 2016.

## Usage

```bash
# Basic usage (default directory)
python visualize_combined_metrics.py

# Custom base directory
python visualize_combined_metrics.py --base-dir Results/weather_transitions

# Custom output directory name
python visualize_combined_metrics.py --output my_combined_analysis
```

## Output Files

The script creates **7 files** in `Results/weather_transitions/combined_metrics/`:

### 1. Individual Feature Plots (5 files)

Each shows one statistical feature across all transitions:

- **`combined_mean_temperature.png`** - Mean temperature progression
- **`combined_mean_humidity.png`** - Mean humidity progression
- **`combined_std_temperature.png`** - Temperature std dev progression
- **`combined_std_humidity.png`** - Humidity std dev progression
- **`combined_correlation.png`** - Correlation progression

**Features:**
- Blue line: Pure interpolation
- Red line: Statistical perturbation
- Gray dashed vertical lines: Transition boundaries
- Labels at top: Each transition (e.g., "2006→2007")
- X-axis: Global frame number (continuous across all transitions)
- Y-axis: Value of the statistic

### 2. Comprehensive Overview Plot (1 file)

- **`combined_all_features_overview.png`** - All 5 features in one figure
  - Vertically stacked subplots
  - Shows complete picture at a glance
  - Perfect for presentations or papers

### 3. Summary Statistics Table (1 file)

- **`combined_summary_statistics.csv`** - Statistical summary
  - Mean and std dev for each feature in each transition
  - Compares interpolation vs perturbation
  - Useful for quantitative analysis

## Features

### 1. Continuous Frame Numbers

Instead of restarting at 0 for each transition, frames are numbered continuously:
- 2006→2007: Frames 0-50
- 2007→2008: Frames 51-100
- 2008→2009: Frames 101-150
- ... and so on

First frame of each transition (except 2006→2007) is skipped to avoid duplication since it's the same as the last frame of the previous transition.

### 2. Transition Boundaries

Gray dashed vertical lines mark where one year ends and the next begins, making it easy to see individual transitions within the combined view.

### 3. Transition Labels

Each transition is labeled at the top of the plot (e.g., "2006→2007"), positioned at the midpoint of that transition's frames.

### 4. Dual Comparison

Every plot shows both:
- **Blue line**: Pure linear interpolation (baseline)
- **Red line**: Statistical perturbation (improved)

This makes it easy to see how perturbation affects each feature across all years.

## Example Output Interpretation

### Reading a Combined Plot

```
Combined Mean Temperature Progression
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        2006→2007  2007→2008  2008→2009  ...  2015→2016
            ↓          ↓          ↓               ↓
    10°C ┤  ╱╲        ╱╲        ╱╲             ╱╲
         │ ╱  ╲      ╱  ╲      ╱  ╲           ╱  ╲
     5°C ┤       ╲  ╱    ╲    ╱    ╲         ╱    ╲
         │        ╲╱      ╲  ╱      ╲       ╱      ╲
     0°C ┤                 ╲╱        ╲     ╱        ╲
         └─────────|────────|────────|─────|─────────|──
          0       50      100      150   200       450
                   ↑        ↑        ↑     ↑         ↑
             Transition boundaries (gray dashed lines)

Legend: ── Blue (Interpolation)  ── Red (Perturbation)
```

### What to Look For

1. **Overall Trends**: Does temperature/humidity show seasonal patterns?
2. **Perturbation Effect**: Is the red line closer to ideal than blue?
3. **Consistency**: Are transitions smooth across year boundaries?
4. **Anomalies**: Any sudden jumps or unexpected patterns?

## Technical Details

### Data Aggregation

The script:
1. Scans `Results/weather_transitions/` for all `YYYY_to_YYYY` folders
2. Sorts them by start year (2006, 2007, 2008, ...)
3. Loads CSV frames from each transition's `perturbed/frames_csv/`
4. Calculates statistics from raw CSV data
5. Concatenates all transitions with adjusted frame numbers

### Frame Number Calculation

```python
# First transition (2006→2007): frames 0-50
cumulative_offset = 0
global_frame = local_frame + cumulative_offset

# Second transition (2007→2008): skip frame 0, use 1-50
# becomes global frames 51-100
cumulative_offset = 51
global_frame = local_frame + cumulative_offset (for frames 1-50)
```

### Statistics Calculated

For each frame, both interpolation and perturbation:
- **mean_x**: `np.mean(temperature)`
- **mean_y**: `np.mean(humidity)`
- **std_x**: `np.std(temperature, ddof=1)`
- **std_y**: `np.std(humidity, ddof=1)`
- **correlation**: `np.corrcoef(temperature, humidity)[0,1]`

## Requirements

- Must have run `generate_weather_year_transitions.py` first
- Requires CSV frames in each transition's `perturbed/frames_csv/` folder
- All standard dependencies (pandas, numpy, matplotlib)

## Workflow

### Complete Pipeline

```bash
# Step 1: Generate all transitions
python generate_weather_year_transitions.py

# Step 2: Create individual comparison visualizations (optional)
python visualize_all_weather_transitions.py

# Step 3: Create combined metrics visualization (this script)
python visualize_combined_metrics.py
```

### Quick Test (Single Transition)

If you only have one transition:
```bash
# Still works, just shows one transition
python visualize_combined_metrics.py
```

## Output Sizes

- Individual feature plots: ~160-210 KB each
- Comprehensive overview: ~585 KB
- Summary CSV: ~5 KB
- **Total: ~1.5 MB**

## Customization

### Change plot style

Edit the plotting section to adjust:
```python
# Line width
linewidth=2  # Make thicker/thinner

# Colors
'b-'  # Change blue to another color
'r-'  # Change red to another color

# Alpha (transparency)
alpha=0.7  # 0=transparent, 1=opaque

# Figure size
figsize=(16, 6)  # (width, height) in inches
```

### Change DPI (resolution)

```python
plt.savefig(output_file, dpi=150)  # Increase for higher quality
```

### Add more statistics

Modify `calculate_statistics()` to include additional features like median, range, quartiles, etc.

## Troubleshooting

### "No transition directories found"
**Solution:** Check that `Results/weather_transitions/` contains folders named `YYYY_to_YYYY`

### "CSV directory not found"
**Solution:** Run `generate_weather_year_transitions.py` first to create CSV frames

### Missing transitions in output
**Solution:** Check that each transition folder has `perturbed/frames_csv/` with frame CSVs

### Plot looks cluttered
**Solution:** Reduce number of transitions or increase figure size in code

## Comparison: Individual vs Combined

| Aspect | Individual Plots | Combined Plot |
|--------|-----------------|---------------|
| **Scope** | One transition | All transitions |
| **Files** | 5 per transition | 5 total |
| **Frame numbers** | 0-50 each | 0-500 continuous |
| **Year boundaries** | Not shown | Marked with lines |
| **Overall trend** | Hard to see | Easy to see |
| **Paper figures** | Multiple needed | One comprehensive |

## Use Cases

### Research Paper
Use `combined_all_features_overview.png` as a comprehensive figure showing the complete methodology across all years.

### Presentation
Use individual combined plots (e.g., `combined_mean_temperature.png`) for focused discussion of each feature.

### Analysis
Use `combined_summary_statistics.csv` for quantitative comparisons and statistical tests.

## Next Steps

After generating combined plots:

1. **Review for patterns**
   - Seasonal variations
   - Year-to-year changes
   - Perturbation effectiveness

2. **Use in research**
   - Include in paper figures
   - Reference in methodology
   - Support conclusions

3. **Further analysis**
   - Statistical significance tests
   - Correlation with actual weather events
   - Comparison with other datasets

## Example Commands

```bash
# Basic usage
python visualize_combined_metrics.py

# With custom paths
python visualize_combined_metrics.py \
    --base-dir Results/weather_transitions \
    --output combined_analysis_v2

# Check output
explorer "Results\weather_transitions\combined_metrics"
```

## Summary

This script provides a unified view of all year-to-year transitions, making it easy to:
- ✅ See overall progression from 2006 to 2016
- ✅ Compare interpolation vs perturbation across all years
- ✅ Identify patterns and trends
- ✅ Create publication-ready figures
- ✅ Quantify statistical preservation

**Perfect for understanding the big picture of your weather transitions!**
