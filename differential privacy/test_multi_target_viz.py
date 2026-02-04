"""
Quick test to verify monotonic growth works with multiple targets and generates visualizations.
Tests with a smaller subset: [2.5, 5.0]
"""
from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy import AnalysisConfig

def test_multiple_targets_with_viz():
    """Test that multiple targets work and visualizations are generated."""
    
    print("=" * 70)
    print("TESTING MULTIPLE TARGETS WITH VISUALIZATIONS")
    print("=" * 70)
    print()
    
    config = AnalysisConfig(
        target_displacements=[2.5, 5.0],         # Two targets to test
        stage_increment=0.5,
        iterations_per_stage=10,                 # Reduced for speed
        k_neighbors=10,
        direction_method='monotonic_growth',
        enable_coverage_objective=True,
        run_benchmark_first=True,
        error_budget_factor=0.35,
        min_coverage_factor=0.25,
        displacement_weight=2.0,
        error_weight=1.0,
        use_staged_budget=True,
        save_all_stages=False,
        save_visualizations=True,                 # ✅ ENABLE VISUALIZATIONS
        output_dir='test_results_multi_target'
    )
    
    print("Configuration:")
    print(f"  Targets: {config.target_displacements}%")
    print(f"  Stage increment: {config.stage_increment}%")
    print(f"  Direction: {config.direction_method}")
    print(f"  Save visualizations: {config.save_visualizations}")
    print()
    
    # Create analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Load data
    print("Loading data/circle.csv...")
    analyzer.load_and_initialize('data/circle.csv')
    
    # Run analysis
    print("\nRunning complete analysis...")
    print("Expected: Benchmarks + 2 targets × 3 error types = 6 final results")
    print()
    analyzer.run_complete_analysis()
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print("\nCheck test_results_multi_target/ for:")
    print("  • displacement_2.5%/ folder with 3 CSV files + visualizations")
    print("  • displacement_5.0%/ folder with 3 CSV files + visualizations")
    print()

if __name__ == '__main__':
    test_multiple_targets_with_viz()
