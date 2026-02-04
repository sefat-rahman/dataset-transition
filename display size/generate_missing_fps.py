"""
Run FPS frame generation for missing datasets only.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_frames_new import SimplifiedFrameGenerator

def main():
    """Generate FPS frames for missing datasets."""
    
    # Missing datasets that need FPS reduction
    missing_datasets = [
        "star", "x", "v_lines", "wide_lines", 
        "slant_up", "slant_down", "slant", "random", "rando"
    ]
    
    print("=" * 70)
    print("  GENERATE MISSING FPS REDUCTION FRAMES")
    print("=" * 70)
    print(f"\nDatasets to process: {len(missing_datasets)}")
    print(f"Datasets: {', '.join(missing_datasets)}")
    
    for i, dataset in enumerate(missing_datasets, 1):
        print(f"\n{'='*70}")
        print(f"[{i}/{len(missing_datasets)}] Processing: {dataset}")
        print(f"{'='*70}")
        
        try:
            generator = SimplifiedFrameGenerator(
                dataset_name=dataset,
                final_fraction=0.5,
                random_seed=42
            )
            
            results = generator.generate_all()
            print(f"\n[OK] Successfully completed {dataset}")
            
        except Exception as e:
            print(f"\n[FAIL] ERROR processing {dataset}: {e}")
            import traceback
            traceback.print_exc()
            print(f"Continuing with next dataset...")
    
    print("\n" + "=" * 70)
    print("  ALL PROCESSING COMPLETE")
    print(f"  Processed {len(missing_datasets)} datasets")
    print("=" * 70)


if __name__ == "__main__":
    main()
