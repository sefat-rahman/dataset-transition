"""
Test script to verify all three optimization strategies work.
"""

import sys
from reduction_strategy import ReductionStrategy
from generate_frames import FrameGenerator

def test_all_strategies():
    """Test all three strategies on dino dataset."""
    
    test_dataset = "dino"
    strategies = [
        ReductionStrategy.FPS_ONLY,
        ReductionStrategy.FPS_TOPO_OPT,
        ReductionStrategy.FPS_STAT_OPT
    ]
    
    print("=" * 70)
    print("  TESTING ALL THREE STRATEGIES ON DINO DATASET")
    print("=" * 70)
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n[{i}/{len(strategies)}] Testing: {strategy.name}")
        print("-" * 70)
        
        try:
            generator = FrameGenerator(
                dataset_name=test_dataset,
                strategy=strategy,
                scatter_initial_size=8.0,
                scatter_final_ratio=0.5,
                panel_size=4.0,
                final_fraction=0.5,
                random_seed=42
            )
            
            generator.generate_all_frames()
            print(f"[SUCCESS] {strategy.name} completed")
            
        except Exception as e:
            print(f"[ERROR] {strategy.name} failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    print("\n" + "=" * 70)
    print("  ALL STRATEGIES TESTED SUCCESSFULLY!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = test_all_strategies()
    sys.exit(0 if success else 1)
