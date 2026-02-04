"""
Direct Jump Comparison Script
==============================

This script runs the TDA privacy analysis in DIRECT JUMP mode, where each target
displacement is applied in a single step from the original data (no incremental stages).

Purpose: Compare against the incremental approach to analyze the effect of step size
on optimization quality, computational efficiency, and privacy-utility tradeoffs.

Direct Jump Mode:
- Each target (e.g., 10%) applied directly from original in ONE step
- More iterations per target (50) since no intermediate stages
- Output to results_direct/ folder

Comparison Points:
- Incremental (results/): ORIG → 0.5% → 1.0% → ... → 10% (20 stages × 15 iter = 300 total)
- Direct Jump (results_direct/): ORIG → 10% (1 stage × 50 iter = 50 total)

Usage:
    python run_direct_comparison.py

Author: Generated for comparative analysis
Date: 2024
"""

from pathlib import Path
from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy.core.models import AnalysisConfig

def main():
    """Run direct jump analysis on all datasets for comparison."""
    
    # Define all datasets to process
    datasets = [
        'big_slant',
        'bullseye', 
        'circle',
        'dino',
        'dots',
        'down_parab',
        'h_lines',
        'high_lines',
        'rando',
        'random',
        'slant',
        'slant_down',
        'slant_up',
        'star',
        'v_lines',
        'wide_lines',
        'x'
    ]
    
    # Setup paths
    data_dir = Path(__file__).parent / 'data'
    output_dir = Path(__file__).parent / 'results_direct'
    
    # Configuration for direct jump mode
    # Key: stage_increment=None triggers single-stage sequences
    config = AnalysisConfig(
        target_displacements=[1.0, 2.5, 5.0, 10.0, 15.0, 20.0],  # Skip 0.5% (identical in both modes)
        stage_increment=None,  # Direct jump mode (not 0.5)
        iterations_per_stage=50,  # More iterations since fewer stages
        k_neighbors=10,
        direction_method='uniform',  # Random directions for direct comparison
        save_all_stages=True,
        output_dir=output_dir
    )
    
    print("=" * 80)
    print("DIRECT JUMP COMPARISON ANALYSIS")
    print("=" * 80)
    print(f"Mode: Direct jump (single-stage per target)")
    print(f"Targets: {config.target_displacements}%")
    print(f"Iterations per target: {config.iterations_per_stage}")
    print(f"Direction method: {config.direction_method}")
    print(f"Output directory: {output_dir}")
    print(f"Total datasets: {len(datasets)}")
    print("=" * 80)
    print()
    
    # Process each dataset
    for i, dataset in enumerate(datasets, 1):
        input_file = data_dir / f"{dataset}.csv"
        
        if not input_file.exists():
            print(f"[WARN] Warning: {input_file} not found, skipping...")
            continue
        
        print(f"\n{'='*80}")
        print(f"Processing dataset {i}/{len(datasets)}: {dataset}")
        print(f"{'='*80}\n")
        
        try:
            analyzer = TDAPrivacyAnalyzer(config)
            analyzer.load_and_initialize(str(input_file))
            analyzer.run_complete_analysis()
            print(f"\n[OK] Completed {dataset}")
        except Exception as e:
            print(f"\n[ERROR] Error processing {dataset}: {e}")
            continue
    
    print("\n" + "=" * 80)
    print("DIRECT JUMP ANALYSIS COMPLETE")
    print("=" * 80)
    print(f"Results saved to: {output_dir}")
    print("\nNext steps:")
    print("  1. Compare results_direct/ with results/ (incremental)")
    print("  2. Analyze iteration efficiency and convergence")
    print("  3. Evaluate privacy-utility tradeoffs")
    print("=" * 80)

if __name__ == "__main__":
    main()
