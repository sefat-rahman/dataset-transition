"""
Test the new final-frame optimization strategies.
"""

import sys
from reduction_strategy import ReductionStrategy
from generate_frames import FrameGenerator

def test_final_optimization_strategies():
    """Test FPS_STAT_OPT_FINAL and FPS_TOPO_OPT_FINAL strategies."""
    
    test_dataset = "dino"
    strategies = [
        ReductionStrategy.FPS_STAT_OPT_FINAL,
        ReductionStrategy.FPS_TOPO_OPT_FINAL
    ]
    
    print("=" * 80)
    print("  TESTING FINAL-FRAME OPTIMIZATION STRATEGIES")
    print("=" * 80)
    print(f"\nDataset: {test_dataset}")
    print(f"Concept: Remove points step-by-step with FPS")
    print(f"         Optimize ONLY at the final frame")
    print(f"Frames: 10 (142 -> 132 points)")
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n[{i}/{len(strategies)}] Testing: {strategy.name}")
        print("-" * 80)
        
        try:
            generator = FrameGenerator(
                dataset_name=test_dataset,
                strategy=strategy,
                scatter_initial_size=8.0,
                scatter_final_ratio=0.5,
                panel_size=4.0,
                final_fraction=0.93,  # 142 -> 132 = 10 frames
                random_seed=42
            )
            
            generator.generate_all_frames()
            print(f"\n[SUCCESS] {strategy.name} completed")
            
        except Exception as e:
            print(f"\n[ERROR] {strategy.name} failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    print("\n" + "=" * 80)
    print("  ALL FINAL-FRAME OPTIMIZATION STRATEGIES TESTED SUCCESSFULLY!")
    print("=" * 80)
    print("\nKey difference from step-by-step optimization:")
    print("  - Frames 0-9: FPS removal only (no perturbation)")
    print("  - Frame 10 (final): FPS + Perturbation optimization")
    print("\nBenefit: Much faster! Only optimizes once instead of every frame.")
    
    return True

if __name__ == "__main__":
    success = test_final_optimization_strategies()
    sys.exit(0 if success else 1)
