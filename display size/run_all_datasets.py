"""
Run complete workflow on all 16 datasets.
Generates FPS frames + optimized final frames for each dataset.
"""

from generate_frames import FrameGenerator
from reduction_strategy import ReductionStrategy
from optimize_final_frames import optimize_final_frames
import pandas as pd
import os

# All 16 datasets
DATASETS = [
    "big_slant", "bullseye", "circle", "dino", "dots", "down_parab",
    "h_lines", "high_lines", "rando", "random", "slant_down", "slant_up",
    "slant", "star", "v_lines", "wide_lines", "x"
]

def process_dataset(dataset_name):
    """Process a single dataset through complete workflow."""
    print("\n" + "="*80)
    print(f"  PROCESSING DATASET: {dataset_name.upper()}")
    print("="*80)
    
    # Step 1: Generate FPS frames
    print(f"\n[{dataset_name}] Step 1: Generating FPS frames...")
    generator = FrameGenerator(
        dataset_name=dataset_name,
        strategy=ReductionStrategy.FPS_ONLY,
        final_fraction=0.5,
        random_seed=42
    )
    generator.generate_all_frames()
    
    # Step 2: Optimize final frame
    print(f"\n[{dataset_name}] Step 2: Optimizing final frame...")
    df = pd.read_csv(f"data/{dataset_name}.csv")
    n_original = len(df)
    n_final = int(n_original * 0.5)
    n_frames = n_original - n_final + 1
    
    results = optimize_final_frames(dataset_name, n_frames)
    
    print(f"\n[{dataset_name}] ✓ Complete!")
    print(f"  Output: Result/FPS_ONLY/{dataset_name}/")
    
    return results


def main():
    """Process all datasets."""
    print("="*80)
    print("  BATCH PROCESSING: ALL 16 DATASETS")
    print("="*80)
    print(f"\nDatasets to process: {len(DATASETS)}")
    print(f"List: {', '.join(DATASETS)}")
    
    results_summary = {}
    failed_datasets = []
    
    for i, dataset in enumerate(DATASETS, 1):
        print(f"\n\n{'='*80}")
        print(f"  DATASET {i}/{len(DATASETS)}: {dataset.upper()}")
        print(f"{'='*80}")
        
        try:
            results = process_dataset(dataset)
            results_summary[dataset] = results
            print(f"\n✓ {dataset} completed successfully")
        except Exception as e:
            print(f"\n✗ {dataset} FAILED with error: {e}")
            failed_datasets.append(dataset)
    
    # Final summary
    print("\n\n" + "="*80)
    print("  BATCH PROCESSING COMPLETE")
    print("="*80)
    print(f"\nTotal datasets: {len(DATASETS)}")
    print(f"Successful: {len(results_summary)}")
    print(f"Failed: {len(failed_datasets)}")
    
    if failed_datasets:
        print(f"\nFailed datasets: {', '.join(failed_datasets)}")
    
    # Print optimization summary
    print("\n" + "="*80)
    print("  OPTIMIZATION RESULTS SUMMARY")
    print("="*80)
    print(f"\n{'Dataset':<15} {'Stat Impr':<12} {'Topo Impr':<12} {'Dens Impr':<12}")
    print("-" * 80)
    
    for dataset in DATASETS:
        if dataset in results_summary:
            r = results_summary[dataset]
            stat_impr = r['stat_improvement']
            topo_impr = r['topo_improvement']
            dens_impr = r['dens_improvement']
            print(f"{dataset:<15} {stat_impr:>10.1f}%  {topo_impr:>10.1f}%  {dens_impr:>10.1f}%")
    
    print("\n" + "="*80)
    print(f"All results saved to: Result/FPS_ONLY/")
    print("="*80)


if __name__ == "__main__":
    main()
