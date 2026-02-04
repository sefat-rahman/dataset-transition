"""
Run TDA Privacy Analysis with TRUE TOPOLOGICAL DISTANCES ONLY.

This script:
1. Uses ACTUAL bottleneck and Wasserstein distances (not approximations)
2. Runs ONLY topological optimization (skips statistical and density)
3. Saves results to separate folder: results_topological_true/

Distance Metrics Used:
- Bottleneck H0 (GUDHI)
- Bottleneck H1 (GUDHI)
- Wasserstein H0 (GUDHI, order=1)
- Wasserstein H1 (GUDHI, order=1)
- Combined: Average of all four distances
"""

import os
import sys
import numpy as np
from pathlib import Path

from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer


def run_topological_only_analysis(
    dataset_path: str,
    target_displacements: list = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0],
    output_dir: str = "results_topological_true"
):
    """
    Run analysis with TRUE topological distances only.
    
    Args:
        dataset_path: Path to dataset CSV file
        target_displacements: List of target displacement percentages
        output_dir: Output directory for results
    """
    
    print("=" * 80)
    print("TDA PRIVACY ANALYSIS - TOPOLOGICAL ONLY (TRUE DISTANCES)")
    print("=" * 80)
    print(f"\nDataset: {dataset_path}")
    print(f"Target Displacements: {target_displacements}%")
    print(f"Output Directory: {output_dir}/")
    print("\nDistance Metrics:")
    print("  • Bottleneck H0 (GUDHI)")
    print("  • Bottleneck H1 (GUDHI)")
    print("  • Wasserstein H0 (GUDHI, order=1)")
    print("  • Wasserstein H1 (GUDHI, order=1)")
    print("  • Combined: Average of all four")
    print("\nOptimization: Topological ONLY (Statistical and Density SKIPPED)")
    print("=" * 80)
    
    # Configuration
    config = AnalysisConfig(
        target_displacements=target_displacements,
        stage_increment=0.5,  # 0.5% incremental steps
        iterations_per_stage=100,  # Candidates per stage
        output_dir=output_dir,
        save_all_stages=False,  # Only save final stages
        max_homology_dimension=1,  # H0 and H1
        grid_size=50,  # For density (not used but required)
        k_neighbors=5,
        random_state=42,
        direction_method='uniform'
    )
    
    # Initialize analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Load data
    if not analyzer.load_and_initialize(dataset_path):
        print("ERROR: Failed to load data")
        return False
    
    # Run analysis
    print("\nStarting analysis...")
    print("NOTE: Only topological optimization will run (statistical and density skipped)\n")
    
    success = analyzer.run_complete_analysis_topological_only()
    
    if success:
        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE!")
        print("=" * 80)
        print(f"\nResults saved to: {output_dir}/")
        print("\nOutput structure:")
        for target in target_displacements:
            print(f"  {output_dir}/displacement_{target}%/")
            print(f"    └── topological.csv  (optimized with TRUE distances)")
        
        return True
    else:
        print("\nERROR: Analysis failed")
        return False


def run_batch_topological_only(
    data_dir: str = "data",
    datasets: list = None,
    target_displacements: list = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
):
    """
    Run topological-only analysis on multiple datasets.
    
    Args:
        data_dir: Directory containing dataset CSV files
        datasets: List of dataset names (without .csv). If None, uses all CSV files.
        target_displacements: List of target displacement percentages
    """
    
    # Auto-detect datasets if not specified
    if datasets is None:
        data_path = Path(data_dir)
        datasets = [f.stem for f in data_path.glob("*.csv")]
        print(f"Auto-detected {len(datasets)} datasets: {datasets}")
    
    print("\n" + "=" * 80)
    print(f"BATCH PROCESSING: {len(datasets)} datasets")
    print("=" * 80)
    
    results = {}
    
    for i, dataset_name in enumerate(datasets, 1):
        print(f"\n[{i}/{len(datasets)}] Processing: {dataset_name}")
        print("-" * 80)
        
        dataset_path = os.path.join(data_dir, f"{dataset_name}.csv")
        
        if not os.path.exists(dataset_path):
            print(f"WARNING: File not found: {dataset_path}, skipping...")
            results[dataset_name] = "File not found"
            continue
        
        try:
            success = run_topological_only_analysis(
                dataset_path=dataset_path,
                target_displacements=target_displacements,
                output_dir="results_topological_true"
            )
            results[dataset_name] = "Success" if success else "Failed"
        
        except Exception as e:
            print(f"ERROR processing {dataset_name}: {e}")
            results[dataset_name] = f"Error: {str(e)}"
    
    # Summary
    print("\n" + "=" * 80)
    print("BATCH PROCESSING COMPLETE")
    print("=" * 80)
    print("\nResults Summary:")
    for dataset_name, status in results.items():
        status_symbol = "✓" if status == "Success" else "✗"
        print(f"  {status_symbol} {dataset_name}: {status}")
    
    success_count = sum(1 for s in results.values() if s == "Success")
    print(f"\nTotal: {success_count}/{len(datasets)} successful")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Run TDA Privacy Analysis with TRUE topological distances only"
    )
    parser.add_argument(
        "--dataset",
        type=str,
        help="Path to single dataset CSV file"
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Run on all datasets in data/ folder"
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="Directory containing dataset files (for batch mode)"
    )
    parser.add_argument(
        "--targets",
        type=str,
        default="1.0,2.5,5.0,10.0,15.0,20.0",
        help="Comma-separated target displacements (e.g., '1.0,5.0,10.0')"
    )
    
    args = parser.parse_args()
    
    # Parse target displacements
    target_displacements = [float(x.strip()) for x in args.targets.split(",")]
    
    if args.batch:
        # Batch mode
        run_batch_topological_only(
            data_dir=args.data_dir,
            target_displacements=target_displacements
        )
    
    elif args.dataset:
        # Single dataset mode
        run_topological_only_analysis(
            dataset_path=args.dataset,
            target_displacements=target_displacements
        )
    
    else:
        # Default: Run on circle dataset
        print("No dataset specified. Running default example on circle.csv\n")
        run_topological_only_analysis(
            dataset_path="data/circle.csv",
            target_displacements=[1.0, 5.0, 10.0]
        )
