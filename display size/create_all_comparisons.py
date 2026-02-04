"""
Create optimization comparison visualizations for all datasets.

This script generates comprehensive comparison visualizations showing:
- Original scatterplot + PD
- All three optimization strategies (topology, statistical, density)
- Error metrics comparison

For all datasets in the data directory.
"""

from pathlib import Path
import subprocess
import sys


def get_datasets(data_dir="data"):
    """Get list of all datasets from CSV files."""
    data_path = Path(data_dir)
    if not data_path.exists():
        print(f"Error: Data directory not found: {data_path}")
        return []
    
    datasets = []
    for csv_file in data_path.glob("*.csv"):
        dataset_name = csv_file.stem
        datasets.append(dataset_name)
    
    return sorted(datasets)


def create_comparison(dataset_name):
    """Create comparison visualization for a dataset."""
    print(f"\n{'=' * 70}")
    print(f"  Processing: {dataset_name.upper()}")
    print(f"{'=' * 70}")
    
    try:
        result = subprocess.run(
            [sys.executable, "visualize_optimization_comparison.py", dataset_name],
            capture_output=True,
            text=True,
            check=True
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error processing {dataset_name}:")
        print(e.stderr)
        return False


def main():
    """Main execution."""
    print("=" * 70)
    print("  CREATING OPTIMIZATION COMPARISONS FOR ALL DATASETS")
    print("=" * 70)
    
    # Get all datasets
    datasets = get_datasets()
    
    if not datasets:
        print("No datasets found!")
        return
    
    print(f"\nFound {len(datasets)} datasets:")
    for i, dataset in enumerate(datasets, 1):
        print(f"  {i:2d}. {dataset}")
    
    print(f"\n{'=' * 70}")
    print("  PROCESSING...")
    print(f"{'=' * 70}")
    
    # Process each dataset
    success_count = 0
    failed = []
    
    for i, dataset in enumerate(datasets, 1):
        print(f"\n[{i}/{len(datasets)}] {dataset}")
        
        if create_comparison(dataset):
            success_count += 1
        else:
            failed.append(dataset)
    
    # Summary
    print(f"\n{'=' * 70}")
    print(f"  SUMMARY")
    print(f"{'=' * 70}")
    print(f"Total datasets: {len(datasets)}")
    print(f"Successfully processed: {success_count}")
    print(f"Failed: {len(failed)}")
    
    if failed:
        print(f"\nFailed datasets:")
        for dataset in failed:
            print(f"  - {dataset}")
    
    print("\nDone!")


if __name__ == "__main__":
    main()
