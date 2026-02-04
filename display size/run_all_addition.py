"""
Run point addition strategy on all datasets.

For each dataset:
1. Add points from 100% to 125% using kNN centroid
2. Optimize the final frame (topology, statistical, density)
3. Generate all visualizations (separate comparisons + combined view)
"""

import subprocess
import sys
from pathlib import Path


# List of all datasets
DATASETS = [
    'dino',
    'star',
    'bullseye',
    'circle',
    'dots',
    'down_parab',
    'h_lines',
    'high_lines',
    'slant_down',
    'slant_up',
    'slant',
    'v_lines',
    'wide_lines',
    'x',
    'big_slant',
    'rando',
    'random'
]


def run_command(command, description):
    """Run a command and report status."""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print(f"{'='*70}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {e}")
        print(f"Output: {e.output}")
        return False


def process_dataset(dataset_name, k=5, skip_if_exists=True):
    """Process a single dataset through the entire pipeline."""
    
    # Check if already processed
    output_dir = Path("Result") / "POINT_ADDITION" / dataset_name
    if skip_if_exists and output_dir.exists():
        comp_files = list(output_dir.glob("comp_orig_vs_*.png"))
        if len(comp_files) >= 4:  # All 4 comparison files exist
            print(f"\n[SKIP] {dataset_name} already processed (found {len(comp_files)} comparison files), skipping...")
            return True
    
    print(f"\n{'#'*70}")
    print(f"# PROCESSING: {dataset_name.upper()}")
    print(f"{'#'*70}")
    
    # Step 1: Add points (100% -> 125%)
    success = run_command(
        f"python add_points.py {dataset_name} {k}",
        f"Step 1: Adding points to {dataset_name} (kNN with k={k})"
    )
    if not success:
        print(f"Failed to add points for {dataset_name}")
        return False
    
    # Step 2: Optimize final frame
    success = run_command(
        f"python optimize_addition_final.py {dataset_name} 0.5 300",
        f"Step 2: Optimizing final frame for {dataset_name}"
    )
    if not success:
        print(f"Failed to optimize final frame for {dataset_name}")
        return False
    
    # Step 3: Generate separate comparison visualizations
    success = run_command(
        f"python visualize_orig_vs_all.py {dataset_name}",
        f"Step 3: Creating separate comparisons for {dataset_name}"
    )
    if not success:
        print(f"Failed to create separate visualizations for {dataset_name}")
        return False
    
    # Step 4: Generate combined overview visualization
    success = run_command(
        f"python visualize_addition_optimization.py {dataset_name}",
        f"Step 4: Creating combined overview for {dataset_name}"
    )
    if not success:
        print(f"Failed to create combined visualization for {dataset_name}")
        return False
    
    print(f"\n[OK] Successfully processed {dataset_name}")
    return True


def main():
    """Process all datasets."""
    print("\n" + "="*70)
    print("  POINT ADDITION PIPELINE - ALL DATASETS")
    print("="*70)
    print(f"\nDatasets to process: {len(DATASETS)}")
    print(f"Datasets: {', '.join(DATASETS)}")
    
    # Optional: Allow user to specify a subset
    if len(sys.argv) > 1:
        datasets_to_process = sys.argv[1:]
        print(f"\nProcessing subset: {', '.join(datasets_to_process)}")
    else:
        datasets_to_process = DATASETS
    
    # Track results
    successful = []
    failed = []
    
    # Process each dataset
    for i, dataset in enumerate(datasets_to_process, 1):
        print(f"\n\n{'='*70}")
        print(f"  DATASET {i}/{len(datasets_to_process)}: {dataset.upper()}")
        print(f"{'='*70}")
        
        if process_dataset(dataset):
            successful.append(dataset)
        else:
            failed.append(dataset)
    
    # Final summary
    print("\n\n" + "="*70)
    print("  FINAL SUMMARY")
    print("="*70)
    print(f"\nTotal datasets: {len(datasets_to_process)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        print(f"\n[OK] Successful datasets:")
        for ds in successful:
            output_dir = Path("Result") / "POINT_ADDITION" / ds
            print(f"   - {ds}: {output_dir}")
    
    if failed:
        print(f"\n[FAIL] Failed datasets:")
        for ds in failed:
            print(f"   - {ds}")
    
    print("\n" + "="*70)
    print("  PIPELINE COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
