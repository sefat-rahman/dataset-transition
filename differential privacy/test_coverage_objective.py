"""
Test coverage-aware objective with direct jump benchmark.

This script tests the new coverage-aware selection that uses:
- Direct jump error as empirical benchmark
- Weighted scoring: param1 * displacement_score + param2 * error_score
- Minimum coverage requirement (25% of target per point)
- Error budget (35% of direct jump error)
"""

from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer
import numpy as np


def test_coverage_objective():
    """Test coverage objective on circle dataset."""
    
    print("=" * 70)
    print("TESTING COVERAGE-AWARE OBJECTIVE")
    print("=" * 70)
    print()
    
    # Configuration with coverage objective enabled
    config = AnalysisConfig(
        # Target displacements
        target_displacements=[5.0, 10.0],  # Start small for testing
        
        # Incremental mode
        stage_increment=0.5,
        iterations_per_stage=15,
        
        # Perturbation settings
        k_neighbors=10,
        direction_method='uniform',
        
        # NEW: Coverage objective configuration
        enable_coverage_objective=True,
        run_benchmark_first=True,           # Run direct jump benchmarks
        error_budget_factor=0.35,           # Allow 35% of direct jump error
        min_coverage_factor=0.25,           # Minimum 25% of target per point
        displacement_weight=2.0,            # param1: prioritize displacement
        error_weight=1.0,                   # param2: error weight
        use_staged_budget=True,             # Scale error budget with progress
        
        # Output
        output_dir="results_coverage_test",
        save_all_stages=False,
        save_visualizations=True
    )
    
    print("Configuration:")
    print(f"  Targets: {config.target_displacements}%")
    print(f"  Stage increment: {config.stage_increment}%")
    print(f"  Iterations per stage: {config.iterations_per_stage}")
    print(f"  Coverage objective: ENABLED")
    print(f"    - Error budget: {config.error_budget_factor * 100:.0f}% of direct jump")
    print(f"    - Min coverage: {config.min_coverage_factor * 100:.0f}% of target per point")
    print(f"    - Displacement weight (param1): {config.displacement_weight}")
    print(f"    - Error weight (param2): {config.error_weight}")
    print(f"    - Staged budget: {config.use_staged_budget}")
    print()
    
    # Initialize analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Load dataset
    data_path = "data/circle.csv"
    print(f"Loading dataset: {data_path}")
    success = analyzer.load_and_initialize(data_path)
    
    if not success:
        print("Failed to load dataset!")
        return
    
    print(f"  Data points: {len(analyzer.original_data)}")
    print(f"  Data range: X=[{analyzer.data_properties.x_range[0]:.2f}, {analyzer.data_properties.x_range[1]:.2f}], "
          f"Y=[{analyzer.data_properties.y_range[0]:.2f}, {analyzer.data_properties.y_range[1]:.2f}]")
    print()
    
    # Run analysis
    analyzer.run_complete_analysis()
    
    # Analyze results
    print("\n" + "=" * 70)
    print("ANALYZING RESULTS")
    print("=" * 70)
    
    for target in config.target_displacements:
        print(f"\nTarget: {target}%")
        print("-" * 40)
        
        # Check if benchmarks were created
        if target in analyzer.direct_jump_benchmarks:
            benchmarks = analyzer.direct_jump_benchmarks[target]
            print(f"Direct jump benchmarks:")
            for error_type in ['topological', 'statistical', 'density']:
                benchmark = benchmarks[error_type]
                budget = benchmark * config.error_budget_factor
                print(f"  {error_type.capitalize()}: {benchmark:.6f} (budget: {budget:.6f})")
        
        # Find final stage result for this target
        for result in analyzer.stage_results:
            if result.target_displacement == target:
                print(f"\nFinal stage ({result.stage_number}):")
                
                for error_type in ['topological', 'statistical', 'density']:
                    frame = result.best_frames[error_type]
                    error_val = getattr(frame.error_metrics, f"{error_type}_error")
                    
                    # Calculate displacement stats
                    displacement_vectors = frame.data - analyzer.original_data
                    displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
                    scale = min(analyzer.data_properties.x_span, analyzer.data_properties.y_span)
                    displacement_percentages = (displacement_magnitudes / scale) * 100
                    
                    # Coverage calculation
                    min_required = target * config.min_coverage_factor
                    coverage = np.mean(displacement_percentages >= min_required)
                    
                    print(f"\n  {error_type.capitalize()}:")
                    print(f"    Error: {error_val:.6f}")
                    
                    if target in analyzer.direct_jump_benchmarks:
                        benchmark = analyzer.direct_jump_benchmarks[target][error_type]
                        budget = benchmark * config.error_budget_factor
                        ratio = error_val / benchmark if benchmark > 0 else 0
                        within_budget = "✓" if error_val <= budget else "✗"
                        print(f"    Error ratio: {ratio:.2%} of benchmark {within_budget}")
                        print(f"    Budget: {budget:.6f} (within: {within_budget})")
                    
                    print(f"    Displacement stats:")
                    print(f"      Mean: {np.mean(displacement_percentages):.2f}%")
                    print(f"      Median: {np.median(displacement_percentages):.2f}%")
                    print(f"      Min: {np.min(displacement_percentages):.2f}%")
                    print(f"      Max: {np.max(displacement_percentages):.2f}%")
                    print(f"      Std: {np.std(displacement_percentages):.2f}%")
                    print(f"    Coverage (>={min_required:.2f}%): {coverage:.1%} " + 
                          ("✓" if coverage >= 0.25 else "✗"))
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print(f"Results saved to: {config.output_dir}")


if __name__ == "__main__":
    test_coverage_objective()
