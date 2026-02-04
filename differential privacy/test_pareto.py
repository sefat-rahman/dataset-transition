#!/usr/bin/env python3
"""
Quick test for Pareto + Adaptive Refinement implementation.

Tests on a single dataset (circle.csv) with a single target (2.5%).
"""

from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy import AnalysisConfig
import os


def main():
    print("=" * 70)
    print("TESTING: PARETO OPTIMIZATION + ADAPTIVE REFINEMENT")
    print("=" * 70)
    print()
    
    # Simple test configuration
    config = AnalysisConfig(
        k_neighbors=5,
        target_displacements=[2.5],      # Single target for quick test
        stage_increment=0.5,              # 0.5% increments
        iterations_per_stage=10,          # 10 iterations per stage
        save_visualizations=True,
        save_all_stages=False,
        direction_method='uniform',       # Random directions
        random_state=42,
        output_dir='results_pareto_test',
        enable_coverage_objective=False,  # Use Pareto instead
        run_benchmark_first=False         # No benchmarking
    )
    
    print(f"Test Configuration:")
    print(f"  Target: {config.target_displacements}%")
    print(f"  Stages: {config.get_num_stages_for_target(2.5)} (0.5% increments)")
    print(f"  Iterations per stage: {config.iterations_per_stage}")
    print(f"  Total iterations: {config.get_num_stages_for_target(2.5) * config.iterations_per_stage}")
    print(f"  Output: {config.output_dir}")
    print()
    
    # Create analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Test dataset
    data_path = "data/circle.csv"
    
    if not os.path.exists(data_path):
        print(f"ERROR: {data_path} not found!")
        print("Please ensure circle.csv exists in the data/ directory")
        return False
    
    print(f"Loading dataset: {data_path}")
    
    # Load and initialize
    if not analyzer.load_and_initialize(data_path):
        print("ERROR: Failed to load dataset")
        return False
    
    print()
    print("Running analysis...")
    print()
    
    # Run analysis
    try:
        analyzer.run_complete_analysis()
        print()
        print("=" * 70)
        print("TEST SUCCESSFUL!")
        print("=" * 70)
        print(f"Check results in: {config.output_dir}/")
        print(f"Review summary: {config.output_dir}/ANALYSIS_SUMMARY.csv")
        return True
        
    except Exception as e:
        print()
        print("=" * 70)
        print("TEST FAILED!")
        print("=" * 70)
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
