"""
Run TDA Privacy Analysis with TOPOLOGY OPTIMIZATION ONLY.

This script uses the actual bottleneck and Wasserstein distances (H0 and H1)
for topological error calculation, averaging all four distances:
- Bottleneck H0
- Bottleneck H1  
- Wasserstein H0
- Wasserstein H1

Statistical and density optimizations are disabled.
Results are saved to: results_topology_only/
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer


def run_topology_only_analysis(
    dataset_name: str,
    target_displacements: list = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0],
    iterations_per_stage: int = 100,
    stage_increment: float = 0.5
):
    """
    Run analysis with TOPOLOGY OPTIMIZATION ONLY.
    
    Args:
        dataset_name: Name of dataset (e.g., 'circle', 'dino')
        target_displacements: List of displacement percentages
        iterations_per_stage: Number of iterations per stage (default: 100)
        stage_increment: Incremental displacement per stage (default: 0.5%)
    """
    
    print("=" * 80)
    print("TDA PRIVACY ANALYSIS - TOPOLOGY ONLY MODE")
    print("=" * 80)
    print(f"Dataset: {dataset_name}")
    print(f"Topological Error: Average of Bottleneck H0/H1 + Wasserstein H0/H1")
    print(f"Target Displacements: {target_displacements}%")
    print(f"Iterations per stage: {iterations_per_stage}")
    print(f"Stage increment: {stage_increment}%")
    print("=" * 80)
    print()
    
    # Load data path
    data_path = f"data/{dataset_name}.csv"
    
    if not os.path.exists(data_path):
        print(f"ERROR: Dataset not found: {data_path}")
        return False
    
    print(f"Loading dataset: {data_path}")
    
    # Run analysis for each target displacement
    for target_disp in target_displacements:
        print("\n" + "=" * 80)
        print(f"TARGET DISPLACEMENT: {target_disp}%")
        print("=" * 80)
        
        # Calculate number of stages
        num_stages = int(target_disp / stage_increment)
        print(f"Number of stages: {num_stages} ({stage_increment}% increments)")
        print()
        
        # Create config for this target
        config_single = AnalysisConfig(
            target_displacements=[target_disp],
            iterations_per_stage=iterations_per_stage,
            max_homology_dimension=1,
            grid_size=50,
            k_neighbors=10,
            random_state=42,
            output_dir="results_topology_only",
            stage_increment=stage_increment,
            save_all_stages=False,
            save_visualizations=True,
            direction_method='uniform'
        )
        
        # Create new analyzer for this target
        analyzer_single = TDAPrivacyAnalyzer(config_single)
        analyzer_single.load_and_initialize(data_path)
        
        # Run analysis for this target
        analyzer_single.run_complete_analysis()
        
        print(f"\n✓ Completed {target_disp}% displacement")
        print(f"  Results saved to: results_topology_only/displacement_{target_disp}%/")
    
    print("\n" + "=" * 80)
    print("TOPOLOGY-ONLY ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"\nResults location: results_topology_only/")
    print("\nGenerated files for each displacement:")
    print("  - topological.csv     (topology-optimized result)")
    print("  - statistical.csv     (identical to topological.csv - not used)")
    print("  - density.csv         (identical to topological.csv - not used)")
    print("\nNote: Only topological.csv contains meaningful results.")
    print("      Statistical and density optimization were disabled.")
    
    return True


def batch_run_topology_only(
    datasets: list = None,
    target_displacements: list = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
):
    """
    Run topology-only analysis on multiple datasets.
    
    Args:
        datasets: List of dataset names. If None, uses key datasets.
        target_displacements: List of displacement percentages
    """
    
    if datasets is None:
        # Key datasets for analysis
        datasets = [
            'circle',
            'dino', 
            'star',
            'bullseye',
            'dots',
            'x'
        ]
    
    print("=" * 80)
    print("BATCH TOPOLOGY-ONLY ANALYSIS")
    print("=" * 80)
    print(f"Datasets: {', '.join(datasets)}")
    print(f"Displacements: {target_displacements}%")
    print("=" * 80)
    print()
    
    successful = []
    failed = []
    
    for dataset in datasets:
        print(f"\n{'=' * 80}")
        print(f"Processing: {dataset}")
        print(f"{'=' * 80}\n")
        
        try:
            success = run_topology_only_analysis(
                dataset_name=dataset,
                target_displacements=target_displacements,
                iterations_per_stage=100,
                stage_increment=0.5
            )
            
            if success:
                successful.append(dataset)
            else:
                failed.append(dataset)
        
        except Exception as e:
            print(f"\nERROR processing {dataset}: {e}")
            failed.append(dataset)
    
    # Summary
    print("\n" + "=" * 80)
    print("BATCH ANALYSIS SUMMARY")
    print("=" * 80)
    print(f"Successful: {len(successful)}/{len(datasets)}")
    if successful:
        print(f"  ✓ {', '.join(successful)}")
    
    if failed:
        print(f"\nFailed: {len(failed)}/{len(datasets)}")
        print(f"  ✗ {', '.join(failed)}")
    
    print(f"\nResults saved to: results_topology_only/")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Run TDA Privacy Analysis with Topology Optimization Only'
    )
    parser.add_argument(
        '--dataset',
        type=str,
        help='Dataset name (e.g., circle, dino). If not provided, runs batch mode.'
    )
    parser.add_argument(
        '--targets',
        type=float,
        nargs='+',
        default=[1.0, 2.5, 5.0, 10.0, 15.0, 20.0],
        help='Target displacement percentages (default: 1.0 2.5 5.0 10.0 15.0 20.0)'
    )
    parser.add_argument(
        '--iterations',
        type=int,
        default=100,
        help='Iterations per stage (default: 100)'
    )
    parser.add_argument(
        '--increment',
        type=float,
        default=0.5,
        help='Stage increment percentage (default: 0.5)'
    )
    
    args = parser.parse_args()
    
    if args.dataset:
        # Single dataset mode
        run_topology_only_analysis(
            dataset_name=args.dataset,
            target_displacements=args.targets,
            iterations_per_stage=args.iterations,
            stage_increment=args.increment
        )
    else:
        # Batch mode
        batch_run_topology_only(
            target_displacements=args.targets
        )
