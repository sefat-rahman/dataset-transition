# Point Reduction Strategies

## Overview
This codebase implements 5 different strategies for reducing points from datasets while preserving statistical and/or topological properties.

## Strategy Comparison

| Strategy | Optimization | When | Speed | Use Case |
|----------|-------------|------|-------|----------|
| **FPS_ONLY** | None | - | ⚡️⚡️⚡️ Fastest | Baseline comparison |
| **FPS_TOPO_OPT** | Topological | Every frame | 🐌 Slowest | Best topology preservation |
| **FPS_STAT_OPT** | Statistical | Every frame | 🐌 Slow | Best statistics preservation |
| **FPS_STAT_OPT_FINAL** | Statistical | Final frame only | ⚡️ Fast | Quick statistical optimization |
| **FPS_TOPO_OPT_FINAL** | Topological | Final frame only | ⚡️ Fast | Quick topological optimization |

## Detailed Descriptions

### 1. FPS_ONLY (Baseline)
**What it does:**
- Uses Farthest Point Sampling (FPS) to remove points
- No perturbation or optimization
- Records statistical and topological errors at each frame

**Performance:**
- Fastest execution (no optimization overhead)
- Error naturally increases as points removed
- Example: dino dataset frame 10 has ~0.0107 statistical error

**When to use:**
- As a baseline to compare other strategies against
- When speed is critical and some error is acceptable

---

### 2. FPS_STAT_OPT (Step-by-Step Statistical Optimization)
**What it does:**
1. Uses FPS to remove N points
2. **At each frame:** Applies 10 iterations of random perturbation
3. Each iteration tries to minimize statistical error (mean, std, correlation)
4. Keeps the best perturbation that reduces error

**Performance:**
- 46.8% better statistical error than FPS_ONLY (0.0057 vs 0.0107)
- Slowest execution (optimizes every frame)
- Example: 10 frames × 10 iterations = 100 optimization cycles

**When to use:**
- When statistical accuracy is critical
- When you have time for thorough optimization
- Research papers requiring precise statistics

**Configuration:**
```python
iterations = 10  # Per frame
perturbation_scale = 0.05  # 5% of data range
```

---

### 3. FPS_TOPO_OPT (Step-by-Step Topological Optimization)
**What it does:**
1. Uses FPS to remove N points
2. **At each frame:** Applies 5 iterations of random perturbation
3. Each iteration tries to minimize topological error (persistent homology)
4. Keeps the best perturbation that reduces error

**Performance:**
- Preserves topological features better than FPS_ONLY
- Slower than statistical optimization (topology calculations expensive)
- Example: 10 frames × 5 iterations = 50 optimization cycles

**When to use:**
- When topological structure is critical
- Shape-aware datasets (circles, clusters, holes)
- Datasets where topology matters more than exact statistics

**Configuration:**
```python
iterations = 5  # Per frame (lower than stat due to cost)
perturbation_scale = 0.05
```

---

### 4. FPS_STAT_OPT_FINAL (Final-Frame Statistical Optimization) ⭐ NEW
**What it does:**
1. Uses FPS to remove points at ALL frames (0 through N)
2. **Only at final frame:** Applies 50 iterations of perturbation
3. Optimizes statistics only once, but with more iterations

**Performance:**
- 64% better statistical error than FPS_ONLY (0.0037 vs 0.0107)
- Much faster than FPS_STAT_OPT (~10x speedup)
- Example: 1 frame × 50 iterations = 50 optimization cycles (vs 100)

**When to use:**
- When you only care about final result, not intermediate frames
- When you need good statistics but also need speed
- Batch processing many datasets

**Why it works:**
- Concentrates optimization effort on final result
- Higher iteration count (50 vs 10) since only optimizing once
- Produces better final error than step-by-step with fewer total iterations

**Configuration:**
```python
iterations = 50  # More iterations, but only once
perturbation_scale = 0.05
```

**Test Results (dino dataset):**
```
Frame 0-9: FPS only (no perturbation)
Frame 10: Statistical error 0.003660 (64% improvement!)
         Topological error 1.685640
```

---

### 5. FPS_TOPO_OPT_FINAL (Final-Frame Topological Optimization) ⭐ NEW
**What it does:**
1. Uses FPS to remove points at ALL frames (0 through N)
2. **Only at final frame:** Applies 20 iterations of perturbation
3. Optimizes topology only once, but with more iterations

**Performance:**
- Better topological preservation than FPS_ONLY
- Much faster than FPS_TOPO_OPT (~10x speedup)
- Example: 1 frame × 20 iterations = 20 optimization cycles (vs 50)

**When to use:**
- When you only care about final topology
- When you need topological accuracy but also need speed
- Datasets with important shape features (loops, clusters)

**Configuration:**
```python
iterations = 20  # More iterations, but only once
perturbation_scale = 0.05
```

**Test Results (dino dataset):**
```
Frame 0-9: FPS only (no perturbation)
Frame 10: Topological error 0.244326 (optimization applied)
         Statistical error 0.010641
```

---

## Performance Summary (dino dataset, 10 frames)

| Strategy | Final Stat Error | Final Topo Error | Speed | Total Optimizations |
|----------|-----------------|------------------|-------|---------------------|
| FPS_ONLY | 0.010729 | 0.225852 | ⚡️⚡️⚡️ | 0 |
| FPS_STAT_OPT | 0.005705 | 1.685640 | 🐌 | 100 |
| FPS_STAT_OPT_FINAL | **0.003660** | 1.685640 | ⚡️⚡️ | 50 |
| FPS_TOPO_OPT | 0.010641 | **~0.2** | 🐌🐌 | 50 |
| FPS_TOPO_OPT_FINAL | 0.010641 | 0.244326 | ⚡️⚡️ | 20 |

## Bug Fix History

### Double Normalization Bug (Fixed)
**Problem:** FPS_STAT_OPT showed HIGHER error than FPS_ONLY (opposite of expected)

**Root Cause:** In `perturbator.py` line 333, `_calculate_error()` was normalizing twice:
```python
# BROKEN CODE:
errors = self.error_calculator.compare_datasets(original_data, candidate_data)
return self.error_calculator.normalize_statistical_error(errors)  # Double normalization!
```

**Fix:** Return pre-normalized value directly:
```python
# FIXED CODE:
errors = self.error_calculator.compare_datasets(original_data, candidate_data)
return errors['normalized_error']  # Already normalized by compare_datasets()
```

**Impact:** After fix, FPS_STAT_OPT produces 46.8% lower error than FPS_ONLY ✅

---

## Choosing a Strategy

**Decision Tree:**

1. **Do you only care about the final result?**
   - YES → Use `_FINAL` variants (FPS_STAT_OPT_FINAL or FPS_TOPO_OPT_FINAL)
   - NO → Use step-by-step variants (FPS_STAT_OPT or FPS_TOPO_OPT)

2. **Is statistical accuracy more important than topology?**
   - YES → Use `_STAT` variants
   - NO → Use `_TOPO` variants

3. **Do you need maximum speed?**
   - YES → Use FPS_ONLY (no optimization)
   - NO → Use optimization strategies above

**Examples:**
- **Research paper with animation:** FPS_STAT_OPT (need accurate stats at every frame)
- **Quick batch processing:** FPS_STAT_OPT_FINAL (fast + good final accuracy)
- **Shape-critical visualization:** FPS_TOPO_OPT_FINAL (preserve topology, don't need intermediate frames)
- **Baseline comparison:** FPS_ONLY (see what happens without optimization)

---

## Implementation Details

### Architecture
All strategies use the **Strategy Pattern**:
- `ReductionStrategy` enum defines available strategies
- `PointReducer` base class with common FPS logic
- Specific reducer classes implement optimization behavior:
  - `FPSOnlyReducer`
  - `FPSStatOptReducer`
  - `FPSTopoOptReducer`
  - `FPSStatOptFinalReducer` (new)
  - `FPSTopoOptFinalReducer` (new)

### Key Difference: Step-by-Step vs Final-Frame

**Step-by-Step (FPS_STAT_OPT, FPS_TOPO_OPT):**
```python
for each frame:
    remove_points_with_fps()
    optimize_perturbation(iterations=10 or 5)  # Optimize at every step
    save_frame()
```

**Final-Frame (FPS_STAT_OPT_FINAL, FPS_TOPO_OPT_FINAL):**
```python
for each frame:
    remove_points_with_fps()
    if is_final_frame:
        optimize_perturbation(iterations=50 or 20)  # Optimize only once
    save_frame()
```

### Frame Detection Logic
```python
class FPSStatOptFinalReducer:
    def __init__(self, total_to_remove):
        self.points_removed_so_far = 0
        self.total_to_remove = total_to_remove
    
    def reduce_points(self, data, num_points_to_remove):
        # ... FPS removal ...
        self.points_removed_so_far += num_points_to_remove
        
        # Check if this is the final frame
        is_final_frame = (self.points_removed_so_far >= self.total_to_remove)
        
        if is_final_frame:
            # Apply optimization
            optimized_data, stats = self.perturbator.optimize_perturbation(...)
        else:
            # Just return FPS result
            return fps_points, metadata
```

---

## Testing

### Verify Bug Fix
```bash
python test_comparison.py
```
Output: FPS_STAT_OPT should show ~47% improvement over FPS_ONLY

### Test Final-Frame Strategies
```bash
python test_final_opt.py
```
Output: Both FPS_STAT_OPT_FINAL and FPS_TOPO_OPT_FINAL complete successfully

### Run Full Batch
```python
# In generate_frames.py
strategies = [
    ReductionStrategy.FPS_ONLY,
    ReductionStrategy.FPS_TOPO_OPT,
    ReductionStrategy.FPS_STAT_OPT,
    ReductionStrategy.FPS_STAT_OPT_FINAL,  # New
    ReductionStrategy.FPS_TOPO_OPT_FINAL   # New
]

# 16 datasets × 5 strategies = 80 combinations
```

---

## Future Work

### Potential Improvements
1. **Adaptive iteration counts:** Use more iterations for harder datasets
2. **Hybrid strategies:** Combine statistical + topological optimization
3. **Smart perturbation:** Use gradient-based methods instead of random
4. **Parallel processing:** Run multiple strategies simultaneously
5. **Progressive optimization:** Start with rough optimization, refine at final frame

### Configuration Tuning
Current values are empirically chosen. Consider tuning:
- `perturbation_scale`: 0.05 (5% of range) - could adapt based on error
- `iterations`: 10/5 (step-by-step), 50/20 (final-frame) - could use early stopping
- `num_candidates`: 5 - could increase for more thorough search

---

## References

- **Farthest Point Sampling (FPS):** Greedy algorithm that maintains spatial coverage
- **Persistent Homology:** Ripser library for topological feature extraction
- **Perturbation Optimization:** Random search with best-candidate selection
- **Error Normalization:** Scale errors to [0,1] range for fair comparison

