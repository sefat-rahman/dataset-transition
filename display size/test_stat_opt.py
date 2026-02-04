"""
Quick test of FPS_STAT_OPT only (faster than topology).
"""

import sys
from reduction_strategy import ReductionStrategy
from generate_frames import FrameGenerator

def test_stat_optimization():
    """Test statistical optimization strategy only."""
    
    print("=" * 70)
    print("  TESTING FPS_STAT_OPT STRATEGY")
    print("=" * 70)
    print("\nDataset: dino")
    print("Strategy: FPS + Statistical Optimization")
    print("Iterations: 10 per frame")
    print("Frames to generate: First 10 frames only")
    
    try:
        # Modify to generate only first 10 frames for quick test
        generator = FrameGenerator(
            dataset_name="dino",
            strategy=ReductionStrategy.FPS_STAT_OPT,
            scatter_initial_size=8.0,
            scatter_final_ratio=0.5,
            panel_size=4.0,
            final_fraction=0.93,  # 142 -> 132 = 10 frames
            random_seed=42
        )
        
        print("\nGenerating frames...")
        generator.generate_all_frames()
        
        print("\n" + "=" * 70)
        print("  TEST PASSED!")
        print("  FPS_STAT_OPT is working correctly.")
        print("=" * 70)
        return True
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_stat_optimization()
    sys.exit(0 if success else 1)
