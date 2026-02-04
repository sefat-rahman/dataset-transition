# Bug Fix: Split/Merge Point Count Mismatch in Topological Perturbation

## Issue Description
In topological transitions with split operations (e.g., dino → slant), frames after the split step had inconsistent point counts:
- **Pure interpolation frames**: Correctly had duplicated points after split (e.g., 182 points)
- **Perturbed frames**: Incorrectly retained original point count (e.g., 142 points)

This occurred because the sequential perturbation logic tried to interpolate from the previous perturbed frame to the final frame using `simple_interpolate_frame`, which doesn't handle point count mismatches.

## Root Cause

In `perturbation/topological.py`, Phase 2 logic (after split/merge step) was:

```python
# PHASE 2: Perturb toward final
# Interpolate from previous PERTURBED frame to FINAL
remaining_to_final = n_frames - t + 1
step_alpha = 1.0 / remaining_to_final

influenced_interp_frame = self.engine.simple_interpolate_frame(
    previous_frame=current_frame,  # Has OLD point count
    final_scatter=final,            # Has NEW point count
    alpha=step_alpha,
    frame_number=t,
    total_frames=n_frames
)
```

The `simple_interpolate_frame` method in `perturbation/engine.py` had this fallback:

```python
if len(prev_coords) != len(final_coords):
    # For now, just return previous frame
    return previous_frame  # ❌ Returns old frame with wrong point count!
```

## Solution

Modified Phase 2 logic to use the **pure interpolation frames** (which correctly handle split/merge) instead of trying to do sequential interpolation:

```python
elif has_merge_split and t > merge_split_step:
    # PHASE 2: After split/merge - use pure interpolation frame
    # Cannot do sequential perturbation here because point count changed
    # Use the pure interpolation frame (which handles split/merge correctly)
    influenced_interp_frame = pure_interpolated_frames[t]
    
    # Perturb to match ideal distance from initial
    perturbed_frame, strength = self.perturb_single_frame(
        influenced_interp_frame, initial_frame, ideal_target_distance
    )
```

## Impact

### Before Fix
- Frame 40 (at split): 142 points (both interp and perturb) ✓
- Frame 41 (after split): 
  - Interpolation: 182 points ✓
  - **Perturbed: 142 points** ❌ (Wrong!)

### After Fix  
- Frame 40 (at split): 142 points (both interp and perturb) ✓
- Frame 41 (after split):
  - Interpolation: 182 points ✓
  - **Perturbed: 182 points** ✓ (Correct!)

## Trade-off

**Phase 1** (before split/merge):
- ✓ Uses sequential perturbation (each frame builds on previous perturbed frame)
- ✓ Smooth progression

**Phase 2** (after split/merge):
- ✓ Correct point count (uses pure interpolation frames)
- ⚠️ No longer sequential from previous perturbed frame
- ✓ Still achieves smooth topological progression (perturbation still applied)

This is a reasonable trade-off because:
1. Point count correctness is critical for visualization
2. Topological smoothness is still maintained through perturbation
3. The split/merge operation itself creates a discontinuity anyway

## Performance Optimization

Also disabled bottleneck distance calculations in `generate_topo_perturbation.py` for faster testing:

```python
topo_metrics = [
    ('wasserstein', 0, 'H0_wasserstein'),
    ('wasserstein', 1, 'H1_wasserstein'),
    # ('bottleneck', 0, 'H0_bottleneck'),  # Commented out - too slow
    # ('bottleneck', 1, 'H1_bottleneck')   # Commented out - too slow
]
```

Bottleneck calculations can be re-enabled for final production runs.

## Files Modified

1. **`perturbation/topological.py`**
   - Line ~283-291: Modified Phase 2 logic to use pure interpolation frames

2. **`generate_topo_perturbation.py`**
   - Line ~135-139: Disabled bottleneck metrics (commented out)

## Verification

Tested with: `python generate_topo_perturbation.py dino slant --n-frames 50`

Results:
- ✅ Frame 40: 143 lines (142 points + header) in both interp and perturb
- ✅ Frame 41: 183 lines (182 points + header) in both interp and perturb
- ✅ Split operation properly handled
- ✅ Visualization will show correct point counts

---

**Date**: November 12, 2025  
**Status**: ✅ Fixed and Verified  
**Test Case**: dino → slant (142 → 182 points, split at frame 40)
