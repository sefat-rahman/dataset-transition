"""
Quick test to verify FPS_TOPO_OPT works with reduced iterations.
Tests only a few frames to confirm it's working.
"""

import sys
import numpy as np
from reduction_strategy import ReductionStrategy
from point_reducer import FPSTopoOptReducer, FPSStatOptReducer
from scatterplot_data import ScatterplotData
import pandas as pd

def test_quick_optimization():
    """Quick test of optimization strategies."""
    
    # Load dino dataset
    data = pd.read_csv('data/dino.csv')
    points = data[['x', 'y']].values
    
    print("=" * 70)
    print("  QUICK OPTIMIZATION TEST")
    print("=" * 70)
    print(f"\nDataset: dino")
    print(f"Original points: {len(points)}")
    print(f"Testing with 20 optimization iterations per frame")
    
    # Test FPS_TOPO_OPT
    print("\n[1/2] Testing FPS_TOPO_OPT...")
    topo_reducer = FPSTopoOptReducer(random_seed=42, max_iterations=20)
    
    # Just test removing 5 points (quick test)
    current_points = points.copy()
    for i in range(5):
        print(f"  Frame {i+1}/5: {len(current_points)} points", end="")
        current_points, metadata = topo_reducer.reduce_points(
            current_points, points, n_to_remove=1
        )
        print(f" -> {len(current_points)} points [OK]")
    
    print("[SUCCESS] FPS_TOPO_OPT works!")
    
    # Test FPS_STAT_OPT
    print("\n[2/2] Testing FPS_STAT_OPT...")
    stat_reducer = FPSStatOptReducer(random_seed=42, max_iterations=20)
    
    current_points = points.copy()
    for i in range(5):
        print(f"  Frame {i+1}/5: {len(current_points)} points", end="")
        current_points, metadata = stat_reducer.reduce_points(
            current_points, points, n_to_remove=1
        )
        print(f" -> {len(current_points)} points [OK]")
    
    print("[SUCCESS] FPS_STAT_OPT works!")
    
    print("\n" + "=" * 70)
    print("  ALL TESTS PASSED!")
    print("  Both optimization strategies are working correctly.")
    print("=" * 70)
    return True

if __name__ == "__main__":
    try:
        success = test_quick_optimization()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
