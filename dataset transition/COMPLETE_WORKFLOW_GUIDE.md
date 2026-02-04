# Complete Guide: Weather Transitions with Enhanced Visualization

## Overview
This guide covers the complete workflow for creating weather year-to-year transitions with enhanced visualizations.

---

## Part 1: Generate Transitions

### Script: `generate_weather_year_transitions.py`

Creates statistical transitions between consecutive years using the statistical perturbation algorithm.

**Input:** Weather CSV files (Temperature & Humidity)
**Output:** Baseline and perturbed frames with metrics

### Commands

```bash
# Generate all transitions (2006→2007, 2007→2008, ..., 2015→2016)
python generate_weather_year_transitions.py

# Specific year range
python generate_weather_year_transitions.py --start-year 2006 --end-year 2010

# Quick test (fewer frames)
python generate_weather_year_transitions.py --years 2006 2007 --n-frames 20

# High quality (more frames)
python generate_weather_year_transitions.py --n-frames 100
```

### Output Structure
```
Results/weather_transitions/
└── YYYY_to_YYYY/               # e.g., 2006_to_2007
    ├── baseline/
    │   ├── frames/             # Pure interpolation visualizations
    │   ├── frames_csv/         # CSV data
    │   ├── metrics/
    │   └── plots/
    └── perturbed/
        ├── frames/             # Perturbed visualizations  
        ├── frames_csv/         # CSV data (INPUT FOR VISUALIZATION)
        ├── metrics/
        │   ├── stat_error.csv
        │   └── feature_values.csv
        └── plots/
```

---

## Part 2: Enhanced Visualization (NEW!)

### Problem with Original Visualizations
- ❌ Fixed scale (doesn't adapt to data)
- ❌ Separate files for interpolation vs perturbation
- ❌ No statistical information displayed

### Solution: New Visualization Scripts

#### Script 1: `visualize_weather_transitions.py`
Visualizes a single transition with enhanced features.

#### Script 2: `visualize_all_weather_transitions.py`
Batch processes all transitions.

### Commands

```bash
# Visualize one transition
python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007

# Visualize all transitions
python visualize_all_weather_transitions.py

# Custom output directory
python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007 --output my_viz

# Batch with specific transitions only
python visualize_all_weather_transitions.py --specific 2006_to_2007 2008_to_2009
```

### Enhanced Output Structure
```
Results/weather_transitions/YYYY_to_YYYY/
└── comparison_viz/              # NEW!
    ├── frame_000_comparison.png  # Side-by-side with stats overlay
    ├── frame_001_comparison.png
    ├── ...
    ├── frame_050_comparison.png
    ├── stats_mean_x_comparison.png        # Temperature mean progression
    ├── stats_mean_y_comparison.png        # Humidity mean progression
    ├── stats_std_x_comparison.png         # Temperature std dev progression
    ├── stats_std_y_comparison.png         # Humidity std dev progression
    └── stats_correlation_comparison.png   # Correlation progression
```

---

## Complete Workflow Examples

### Example 1: Quick Test (Single Transition)

```bash
# Step 1: Generate transition with 20 frames
python generate_weather_year_transitions.py --years 2006 2007 --n-frames 20

# Step 2: Create enhanced visualizations
python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007

# Result: 25 files (20 comparison frames + 5 statistical plots)
```

### Example 2: Research Quality (All Transitions)

```bash
# Step 1: Generate all transitions with 50 frames each
python generate_weather_year_transitions.py --n-frames 50

# Step 2: Create visualizations for all
python visualize_all_weather_transitions.py

# Result: 560 files total (10 transitions × 56 files each)
```

### Example 3: High Quality (Specific Range)

```bash
# Step 1: Generate specific range with many frames
python generate_weather_year_transitions.py \
    --start-year 2006 \
    --end-year 2010 \
    --n-frames 100 \
    --max-strength 15

# Step 2: Visualize
python visualize_all_weather_transitions.py

# Result: High-quality smooth transitions for 2006-2010
```

---

## Enhanced Visualization Features

### 1. Adaptive Scaling ✓
- Automatically calculates global bounds across all frames
- Consistent scales throughout transition
- 5% padding for better visibility

### 2. Side-by-Side Comparison ✓
- **Left (Blue)**: Pure linear interpolation
- **Right (Red)**: Statistical perturbation
- Direct visual comparison

### 3. Statistics Overlay ✓
Each frame shows:
- **n**: Sample count (200)
- **μ(T)**: Mean temperature (°C)
- **μ(H)**: Mean humidity
- **σ(T)**: Std dev temperature (°C)
- **σ(H)**: Std dev humidity
- **r**: Correlation coefficient

### 4. Statistical Progression Plots ✓
- 5 plots comparing interpolation vs perturbation
- Shows how each statistic evolves over frames
- Easy to verify smooth transitions

---

## What Each File Contains

### Comparison Frames (`frame_XXX_comparison.png`)
- Size: ~160 KB each
- Resolution: 150 DPI
- Dimensions: 16×6 inches (1600×600 pixels)
- Format: PNG
- Content: Side-by-side scatter plots with stats

### Statistical Plots (`stats_*_comparison.png`)
- Size: ~110-120 KB each
- Resolution: 150 DPI
- Dimensions: 12×6 inches
- Format: PNG
- Content: Line plots showing progression

---

## Understanding the Output

### Reading Comparison Frames

```
┌──────────────────────────────────────────────────────────┐
│        Weather Transition: 2006 → 2007 | Frame 025       │
├──────────────────────┬───────────────────────────────────┤
│ Pure Interpolation   │ Statistical Perturbation          │
│ (Baseline)           │ (Improved)                        │
├──────────────────────┼───────────────────────────────────┤
│ Blue scatter plot    │ Red scatter plot                  │
│                      │                                   │
│ Stats box (top-left):│ Stats box (top-left):             │
│   n = 200            │   n = 200                         │
│   μ(T) = 5.32°C      │   μ(T) = 5.31°C ← Better match    │
│   μ(H) = 0.785       │   μ(H) = 0.786  ← Better match    │
│   σ(T) = 10.47°C     │   σ(T) = 10.46°C ← Better match   │
│   σ(H) = 0.165       │   σ(H) = 0.165  ← Better match    │
│   r = -0.123         │   r = -0.124    ← Better match    │
└──────────────────────┴───────────────────────────────────┘
```

The **right panel** should have statistics closer to the ideal target.

### Reading Statistical Plots

Each `stats_*_comparison.png` shows:
- **X-axis**: Frame number (0 to N)
- **Y-axis**: Value of the statistic
- **Blue line**: Pure interpolation (may deviate from ideal)
- **Red line**: Statistical perturbation (should be closer to ideal)

---

## Tips & Best Practices

### For Generation
1. Start with fewer frames (`--n-frames 20`) for testing
2. Use default parameters first, adjust if needed
3. Monitor the output for any errors or warnings
4. Check metrics files to verify quality

### For Visualization
1. Generate transitions first (CSV files are required)
2. Test on one transition before batch processing
3. Visualizations can be regenerated anytime (safe to rerun)
4. Original frames remain untouched

### For Analysis
1. Review comparison frames to see visual differences
2. Check statistical plots for smooth progressions
3. Compare perturbed vs interpolated statistics
4. Look for frames where perturbation improves statistics

---

## Troubleshooting

### "CSV directory not found"
**Solution:** Run `generate_weather_year_transitions.py` first

### "No data found in CSV files"
**Solution:** Check CSV format has columns: `point_id`, `x`, `y`

### Slow rendering
**Expected behavior** - Each frame takes ~1 second to render
Progress bar shows current status

### Memory issues
**Solution:** Process one transition at a time:
```bash
python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007
```

---

## File Organization Summary

```
📁 Weather Data/                          # Input data
   ├── weatherHistory_2006_200_samples.csv
   ├── weatherHistory_2007_200_samples.csv
   └── ...

📁 Results/weather_transitions/           # Output
   ├── 2006_to_2007/
   │   ├── baseline/                      # Pure interpolation
   │   │   ├── frames/                    # Original viz (32 KB/frame)
   │   │   └── frames_csv/                # CSV data
   │   ├── perturbed/                     # Statistical perturbation
   │   │   ├── frames/                    # Original viz (32 KB/frame)
   │   │   ├── frames_csv/                # CSV data (USED BY NEW VIZ)
   │   │   ├── metrics/
   │   │   │   ├── stat_error.csv
   │   │   │   └── feature_values.csv
   │   │   └── plots/
   │   └── comparison_viz/                # NEW - Enhanced viz
   │       ├── frame_*_comparison.png     # Side-by-side (160 KB/frame)
   │       └── stats_*_comparison.png     # Progressions (110 KB/plot)
   ├── 2007_to_2008/
   └── ...

📄 Scripts:
   ├── generate_weather_year_transitions.py       # Step 1: Generate
   ├── visualize_weather_transitions.py           # Step 2: Visualize (single)
   └── visualize_all_weather_transitions.py       # Step 2: Visualize (batch)

📄 Documentation:
   ├── WEATHER_TRANSITIONS_README.md              # Generation docs
   ├── VISUALIZATION_README.md                    # Visualization docs
   ├── VISUALIZATION_SUMMARY.md                   # Quick reference
   └── COMPLETE_WORKFLOW_GUIDE.md                 # This file
```

---

## Quick Reference Card

| Task | Command |
|------|---------|
| Generate all transitions | `python generate_weather_year_transitions.py` |
| Generate specific years | `python generate_weather_year_transitions.py --years 2006 2007` |
| Generate with more frames | `python generate_weather_year_transitions.py --n-frames 100` |
| Visualize one transition | `python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007` |
| Visualize all transitions | `python visualize_all_weather_transitions.py` |
| Quick test workflow | See Example 1 above |
| Research quality workflow | See Example 2 above |

---

## Summary

✅ **Generation Script:** Creates transitions with CSV frames
✅ **Visualization Scripts:** Create enhanced comparison views
✅ **Adaptive Scaling:** Fits all data perfectly
✅ **Side-by-Side:** Direct comparison in one image
✅ **Statistics Overlay:** All features displayed
✅ **Progression Plots:** Shows evolution over time
✅ **Documentation:** Comprehensive guides available
✅ **Tested:** Working correctly on 2006→2007

**Ready to use for research and analysis!**
