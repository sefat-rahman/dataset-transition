"""
Compare FPS_ONLY vs FPS_STAT_OPT side-by-side to verify optimization works.
"""

import pandas as pd
import numpy as np
from reduction_strategy import ReductionStrategy
from point_reducer import FPSOnlyReducer, FPSStatOptReducer
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics

def compare_fps_vs_optimization():
    """Direct comparison of FPS_ONLY vs FPS_STAT_OPT."""
    
    # Load dino dataset
    data = pd.read_csv('data/dino.csv')
    original_points = data[['x', 'y']].values
    
    print("=" * 80)
    print("  FPS_ONLY vs FPS_STAT_OPT COMPARISON")
    print("=" * 80)
    print(f"\nDataset: dino")
    print(f"Original points: {len(original_points)}")
    print(f"Target: Remove 10 points (142 -> 132)")
    print(f"Optimization iterations: 10")
    
    # Create reducers
    fps_only = FPSOnlyReducer(random_seed=42)
    fps_stat = FPSStatOptReducer(random_seed=42, max_iterations=10)
    
    # Create error calculator
    error_calc = ErrorMetrics()
    
    # Test by removing 10 points total
    current_points = original_points.copy()
    fps_points = original_points.copy()
    
    print("\n" + "-" * 80)
    print("Removing points one by one...")
    print("-" * 80)
    
    for i in range(10):
        # FPS_ONLY
        fps_points, _ = fps_only.reduce_points(fps_points, original_points, n_to_remove=1)
        fps_data = ScatterplotData(fps_points)
        orig_data = ScatterplotData(original_points)
        fps_errors = error_calc.compare_datasets(orig_data, fps_data, use_current=True)
        fps_stat_error = fps_errors['normalized_error']
        
        # FPS_STAT_OPT
        current_points, metadata = fps_stat.reduce_points(current_points, original_points, n_to_remove=1)
        opt_data = ScatterplotData(current_points)
        opt_errors = error_calc.compare_datasets(orig_data, opt_data, use_current=True)
        opt_stat_error = opt_errors['normalized_error']
        
        improvement = ((fps_stat_error - opt_stat_error) / fps_stat_error) * 100
        
        print(f"  Step {i+1:2d}: {len(fps_points)} pts")
        print(f"    FPS_ONLY:    Stat Error = {fps_stat_error:.6f}")
        print(f"    FPS_STAT_OPT: Stat Error = {opt_stat_error:.6f} ({improvement:+.1f}% improvement)")
    
    print("\n" + "=" * 80)
    print("  FINAL COMPARISON")
    print("=" * 80)
    print(f"  FPS_ONLY final error:     {fps_stat_error:.6f}")
    print(f"  FPS_STAT_OPT final error: {opt_stat_error:.6f}")
    print(f"  Improvement: {improvement:.1f}%")
    
    if opt_stat_error < fps_stat_error:
        print("\n  ✓ SUCCESS: Statistical optimization is working correctly!")
        print(f"    FPS_STAT_OPT produces LOWER error than FPS_ONLY")
        return True
    else:
        print("\n  ✗ WARNING: Optimization did not reduce error")
        print(f"    This suggests the optimization may not be working as expected")
        return False

if __name__ == "__main__":
    import sys
    success = compare_fps_vs_optimization()
    sys.exit(0 if success else 1)
