# Session Summary: Sequential Perturbation Implementation

**Date:** November 7-8, 2025  
**Branch:** master  
**Focus:** Implementing sequential statistical perturbation with recalculating interpolation and MAX error approach

---

## What Was Implemented

### 1. **Error Calculation Change: MEAN → MAX**
- **File:** `perturbation/engine.py` line 140
- **Change:** `np.mean(errors)` → `np.max(errors)`
- **Reason:** Stricter constraint - ensures ALL metrics stay within bounds, not just average
- **Impact:** Perturbation only accepts if it improves the WORST metric

### 2. **Sequential Perturbation Workflow**
- **File:** `perturbation/statistical.py` (complete rewrite of `process_frames_with_interpolator`)

**OLD Approach (WRONG):**
- Generate all interpolation frames at once: `I(t) = Initial + (t/n) * (Final - Initial)`
- Perturb each frame independently
- Problem: Perturbation corrections don't accumulate

**NEW Approach (CORRECT):**
- Pure interpolation (baseline): Each frame builds on previous pure frame
- Perturbed interpolation: Each frame builds on previous PERTURBED frame
- Both use recalculating approach

### 3. **Recalculating Interpolation Logic**

**Key Insight:** Both pure and perturbed use the SAME recalculating approach

```python
# Pure Interpolation (baseline for comparison)
I1 = Initial + (1/10) * (Final - Initial)
I2 = I1 + (1/9) * (Final - I1)
I3 = I2 + (1/8) * (Final - I2)
...
I10 = I9 + (1/1) * (Final - I9) = Final

# Perturbed Interpolation (actual workflow)
I1 = Initial + (1/10) * (Final - Initial)
P1 = perturb(I1)
I2 = P1 + (1/9) * (Final - P1)  # Uses P1, not Initial!
P2 = perturb(I2)
I3 = P2 + (1/8) * (Final - P2)  # Uses P2!
P3 = perturb(I3)
...
```

**Formula:** `I(t) = Previous + (1/remaining_steps) * (Final - Previous)`

**Why this works:**
- Guarantees reaching Final in exactly n_frames steps
- Each step uses previous frame (pure or perturbed) as starting point
- Perturbation corrections accumulate across frames

### 4. **Enhanced CSV Output**
- **File:** `perturbation/recorder.py`

**Three types of metrics saved:**
1. **Pure Interpolated:** Baseline (recalculating without perturbation)
2. **Influenced Interpolated:** From previous perturbed frame (before perturbation)
3. **Perturbed:** After statistical correction

**CSV Structure:**
```
mean_x.csv: frame, pure_interpolated, influenced_interpolated, perturbed, target
stat_error.csv: frame, pure_interp_error, influenced_interp_error, perturbation_error, strength_used, improvement_from_pure
error_breakdown.csv: 18 columns (3 overall + 15 component errors)
```

---

## Results (Test Run: dino → bullseye, 5 frames)

```
Pure interpolation average error:        0.1318  (baseline)
Influenced interpolation average error:  0.1152  (12.6% better than pure)
After perturbation average error:        0.0922  (30.0% better than pure!)
Max error across all frames:             0.1210
Average strength used:                   10.00
```

**Key Finding:** 
- Influenced interpolation (0.1152) is already better than pure (0.1318) BEFORE perturbation
- This proves sequential approach works - improvements accumulate!

---

## Important Workflow Clarification

### Question: Which formula is correct?
**Option 1:** `I2 = P1 + (1/9) * (Final - P1)` ✅ CORRECT  
**Option 2:** `I2 = P1 + (1/9) * (Final - Initial)` ✗ WRONG (would overshoot)

**Current implementation uses Option 1** - confirmed correct!

---

## File Changes Summary

### Modified Files:
1. `perturbation/engine.py`
   - Line 140: Changed error from `np.mean()` to `np.max()`
   - Method `simple_interpolate_frame` already existed and works correctly

2. `perturbation/statistical.py`
   - Completely rewrote `process_frames_with_interpolator` (lines 100-284)
   - Now generates pure interpolation using recalculating approach
   - Sequential perturbation where each frame builds on previous perturbed frame
   - Tracks 3 types: pure, influenced, perturbed

3. `perturbation/recorder.py`
   - Updated `save_metrics_csv` to handle 3 types of metrics
   - Updated `plot_metric_comparisons` to plot all 3 types
   - Updated `save_detailed_error_breakdown` with 3 error columns
   - Changed error calculation explanation to mention MAX approach

### Archived:
- `Results/` → `archive/results_mean_error/` (baseline results before changes)

---

## Current System Status

### ✅ Working:
- Sequential perturbation with recalculating interpolation
- MAX error calculation (stricter than mean)
- CSV generation with 3-way comparison
- Visualization (plots and frame images)
- Handles equal cardinality (one-to-one matching)

### ⚠️ Not Yet Tested:
- Split scenario (dino → slant, 142 → 200 points)
- Merge scenario (slant → dino, 200 → 142 points)
- How `simple_interpolate_frame` handles size mismatch

### 📋 Next Steps (Potential):
1. Test with split/merge scenarios
2. Compare MAX vs MEAN error approaches (archived vs new results)
3. Experiment with different error calculation strategies:
   - Weighted average (prioritize specific metrics)
   - Independent metric routes (optimize each metric separately)
4. Analyze CSV data to verify smoothness improvements

---

## Key Design Decisions

### Why Recalculating Interpolation?
- Traditional: `I(t) = Initial + (t/n) * (Final - Initial)` - fixed percentages
- Recalculating: `I(t) = I(t-1) + (1/remaining) * (Final - I(t-1))` - adaptive
- **Advantage:** Perturbation corrections propagate forward, accumulating improvements

### Why MAX Error?
- Mean error: Can sacrifice one metric to improve others
- Max error: Must improve ALL metrics, stricter constraint
- **Trade-off:** Harder to optimize, but ensures no metric goes wild

### Why Track 3 Types?
- **Pure:** Baseline to measure improvement
- **Influenced:** Shows effect of sequential chaining before perturbation
- **Perturbed:** Final result after statistical correction
- **Purpose:** Understand where improvements come from

---

## Command Reference

### Run Pipeline:
```bash
python run.py <source> <target> --frames N --save-csv [--strength S] [--attempts A]
```

### Example:
```bash
python run.py dino bullseye --frames 10 --save-csv
python run.py dino slant --frames 50 --save-csv     # Split scenario (not tested)
python run.py slant dino --frames 50 --save-csv     # Merge scenario (not tested)
```

### Output Location:
```
Results/<source>_to_<target>/stat/
├── metrics/           # CSV files with all statistics
├── plots/             # Comparison plots
├── frames/            # PNG images of frames
├── frames_csv/        # Point coordinates as CSV
└── summary.txt        # Text summary
```

---

## Technical Notes

### Interpolation Formula Derivation:
With `n` steps remaining, moving `1/n` of the remaining distance guarantees arrival:
```
Step 1: Move 1/n    → (n-1)/n remaining
Step 2: Move 1/(n-1) of (n-1)/n → (n-2)/n remaining
Step 3: Move 1/(n-2) of (n-2)/n → (n-3)/n remaining
...
Step n: Move 1/1 of 1/n → 0 remaining = Final ✓
```

This is a **telescoping sequence** that converges to Final exactly.

### Error Calculation Details:
```python
errors = [error_mean_x, error_mean_y, error_std_x, error_std_y, error_corr]

# Each component normalized:
# - If range > 0.1: error / range
# - If range ≤ 0.1: absolute error (avoid amplification)

# Correlation always: error / 2.0 (range is [-1, 1])

overall_error = np.max(errors)  # Changed from np.mean()
```

---

## Code Quality

- **Total LOC:** ~2000 lines across modules (from cleanup session)
- **Main entry point:** `run.py` (unified script)
- **Module structure:** Clean separation (matching, interpolation, perturbation, constraints, visualization)
- **Testing:** Verified on dino→bullseye with 5 and 10 frames

---

## Context for Next Session

**Current state:** Sequential perturbation with MAX error and recalculating interpolation is implemented and tested on equal cardinality scenario.

**To continue:**
1. Review files: `perturbation/statistical.py`, `perturbation/engine.py`, `perturbation/recorder.py`
2. Check Results folder for latest CSV output
3. Ready for further experimentation or testing on split/merge scenarios

**Key files to understand:**
- `perturbation/statistical.py` lines 133-228: Sequential workflow implementation
- `perturbation/engine.py` line 140: MAX error calculation
- `perturbation/engine.py` lines 169-218: `simple_interpolate_frame` method
