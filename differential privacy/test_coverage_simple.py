"""
Simple test of coverage-aware objective (no visualizations).
Tests the core functionality without creating plots.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Import analyzer
from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy.core.models import AnalysisConfig


def test_coverage_objective():
    """Test coverage-aware objective function with benchmarking."""
    
    print("\n" + "=" * 70)
    print("TESTING COVERAGE-AWARE OBJECTIVE (NO VISUALIZATIONS)")
    print("=" * 70)
    
    # Configuration
    targets = [5.0]  # Only test 5% for speed
    config = AnalysisConfig(
        # Core parameters
        target_displacements=targets,
        output_dir="results_coverage_simple",
        stage_increment=0.5,
        iterations_per_stage=10,  # Reduced from 15 for speed
        k_neighbors=10,
        direction_method='monotonic_growth',  # NEW: Use monotonic growth directions
        
        # Coverage objective settings
        enable_coverage_objective=True,
        error_budget_factor=0.35,        # Allow 35% of direct jump error
        min_coverage_factor=0.25,        # Require 25% of target per point minimum
        displacement_weight=2.0,         # param1: weight for displacement score
        error_weight=1.0,                # param2: weight for error score
        use_staged_budget=True,          # Scale budget with stage progress
        run_benchmark_first=True,        # Run direct jump to get benchmarks
        
        # Output settings
        save_visualizations=False,       # Disable visualizations for this test
        save_all_stages=False
    )
    
    print(f"\n  Mode: INCREMENTAL (stage_increment={config.stage_increment}%)")
    print(f"Configuration:")
    print(f"  Targets: {targets}%")
    print(f"  Stage increment: {config.stage_increment}%")
    print(f"  Iterations per stage: {config.iterations_per_stage}")
    print(f"  Coverage objective: {'ENABLED' if config.enable_coverage_objective else 'DISABLED'}")
    print(f"    - Error budget: {int(config.error_budget_factor * 100)}% of direct jump")
    print(f"    - Min coverage: {int(config.min_coverage_factor * 100)}% of target per point")
    print(f"    - Displacement weight (param1): {config.displacement_weight}")
    print(f"    - Error weight (param2): {config.error_weight}")
    print(f"    - Staged budget: {config.use_staged_budget}")
    
    # Load data
    dataset_path = "data/circle.csv"
    print(f"\nLoading dataset: {dataset_path}")
    
    # Initialize analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    analyzer.load_and_initialize(dataset_path)
    
    # Run analysis
    analyzer.run_complete_analysis()
    
    # Verify benchmarks were created
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    
    if analyzer.direct_jump_benchmarks:
        print(f"\n✓ Benchmarks created for {len(analyzer.direct_jump_benchmarks)} targets:")
        for target, errors in analyzer.direct_jump_benchmarks.items():
            print(f"  {target}%: topo={errors['topological']:.6f}, stat={errors['statistical']:.6f}, dens={errors['density']:.6f}")
    else:
        print("\n✗ No benchmarks found!")
    
    # Check displacement coverage for each target
    for target in targets:
        print(f"\n--- Target {target}% Results ---")
        
        for error_type in ['topological', 'statistical', 'density']:
            csv_path = f"results_coverage_simple/displacement_{target}%/circle_{target}%_{error_type}.csv"
            
            if Path(csv_path).exists():
                # Load original and perturbed data
                original_df = pd.read_csv(dataset_path)
                perturbed_df = pd.read_csv(csv_path)
                
                # Calculate displacements
                displacements = np.sqrt(
                    (perturbed_df['x'].values - original_df['x'].values)**2 +
                    (perturbed_df['y'].values - original_df['y'].values)**2
                )
                
                # Calculate data range for percentage
                data_range = np.sqrt(
                    (original_df['x'].max() - original_df['x'].min())**2 +
                    (original_df['y'].max() - original_df['y'].min())**2
                )
                
                displacement_pct = (displacements / data_range) * 100
                
                # Calculate coverage (points meeting minimum threshold)
                min_threshold = target * config.min_coverage_factor
                coverage_count = np.sum(displacement_pct >= min_threshold)
                coverage_pct = (coverage_count / len(displacement_pct)) * 100
                
                print(f"\n{error_type.upper()}:")
                print(f"  Mean displacement: {displacement_pct.mean():.2f}%")
                print(f"  Median displacement: {np.median(displacement_pct):.2f}%")
                print(f"  Min displacement: {displacement_pct.min():.2f}%")
                print(f"  Max displacement: {displacement_pct.max():.2f}%")
                print(f"  Coverage (>={min_threshold:.2f}%): {coverage_count}/{len(displacement_pct)} = {coverage_pct:.1f}%")
                
                # Check if meets requirements
                if coverage_pct >= config.min_coverage_factor * 100:
                    print(f"  ✓ PASS: Coverage meets minimum {config.min_coverage_factor * 100}%")
                else:
                    print(f"  ✗ FAIL: Coverage below minimum {config.min_coverage_factor * 100}%")
                
                # Check error budget (if benchmark exists)
                if target in analyzer.direct_jump_benchmarks:
                    benchmark_error = analyzer.direct_jump_benchmarks[target][error_type]
                    allowed_error = benchmark_error * config.error_budget_factor
                    
                    # Get final error from analyzer's results
                    # This would need to be tracked during analysis - simplified for now
                    print(f"  Benchmark error: {benchmark_error:.6f}")
                    print(f"  Allowed budget: {allowed_error:.6f} ({int(config.error_budget_factor * 100)}%)")
            else:
                print(f"\n{error_type.upper()}: File not found - {csv_path}")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    test_coverage_objective()
