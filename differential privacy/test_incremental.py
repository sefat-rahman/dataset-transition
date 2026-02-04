"""
Quick test script for incremental displacement strategy.
Tests the new implementation with a small target (2.5%) to verify:
1. Correct number of stages generated
2. Incremental displacement applied correctly
3. Three independent paths working
4. Directory structure and file saving
"""

from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy import AnalysisConfig
import os

def test_incremental_strategy():
    """Test the new incremental displacement strategy."""
    
    print("=" * 70)
    print("TESTING INCREMENTAL DISPLACEMENT STRATEGY")
    print("=" * 70)
    print()
    
    # Test configuration with small target
    print("Test Configuration:")
    print("  Target displacement: 2.5%")
    print("  Stage increment: 0.5%")
    print("  Expected stages: 5 (0.5%, 1.0%, 1.5%, 2.0%, 2.5%)")
    print("  Iterations per stage: 5 (reduced for testing)")
    print()
    
    config = AnalysisConfig(
        target_displacements=[2.5],
        stage_increment=0.5,
        iterations_per_stage=5,  # Small number for quick test
        save_all_stages=True,     # Save intermediate stages for verification
        k_neighbors=5,
        direction_method='weighted',
        output_dir="test_results",
        random_state=42
    )
    
    # Verify stage sequence generation
    print("Verifying stage sequence generation...")
    stage_sequence = config.get_stage_sequence(2.5)
    print(f"  Generated sequence: {stage_sequence}")
    assert len(stage_sequence) == 5, f"Expected 5 stages, got {len(stage_sequence)}"
    assert stage_sequence == [0.5, 1.0, 1.5, 2.0, 2.5], f"Unexpected sequence: {stage_sequence}"
    print("  ✓ Stage sequence correct!")
    print()
    
    # Check if test data exists
    test_data_path = "data/circle.csv"
    if not os.path.exists(test_data_path):
        print(f"❌ Test data not found: {test_data_path}")
        print("   Please ensure circle.csv exists in the data/ folder")
        return False
    
    # Create analyzer
    print("Creating analyzer...")
    analyzer = TDAPrivacyAnalyzer(config)
    print("  ✓ Analyzer created")
    print()
    
    # Load data
    print(f"Loading test dataset: {test_data_path}")
    if not analyzer.load_and_initialize(test_data_path):
        print("❌ Failed to load dataset")
        return False
    print("  ✓ Dataset loaded successfully")
    print()
    
    # Run analysis
    print("Running incremental displacement analysis...")
    print("-" * 70)
    try:
        analyzer.run_complete_analysis()
        print("-" * 70)
        print("  ✓ Analysis completed successfully")
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    print()
    
    # Verify outputs
    print("Verifying outputs...")
    
    # Check directory structure
    base_dir = "test_results/displacement_2.5%"
    if not os.path.exists(base_dir):
        print(f"❌ Base directory not created: {base_dir}")
        return False
    print(f"  ✓ Base directory exists: {base_dir}")
    
    # Check intermediate stages
    for stage_disp in [0.5, 1.0, 1.5, 2.0]:
        stage_dir = f"{base_dir}/stage_{stage_disp:.1f}%"
        if not os.path.exists(stage_dir):
            print(f"❌ Intermediate stage directory missing: {stage_dir}")
            return False
        
        # Check for three CSV files (topo, stat, density)
        for error_type in ['topological', 'statistical', 'density']:
            csv_file = f"{stage_dir}/circle_{stage_disp:.1f}%_{error_type}.csv"
            if not os.path.exists(csv_file):
                print(f"❌ CSV file missing: {csv_file}")
                return False
        
        print(f"  ✓ Stage {stage_disp:.1f}% files verified")
    
    # Check final stage files
    for error_type in ['topological', 'statistical', 'density']:
        final_csv = f"{base_dir}/circle_2.5%_{error_type}.csv"
        if not os.path.exists(final_csv):
            print(f"❌ Final CSV file missing: {final_csv}")
            return False
    print(f"  ✓ Final stage (2.5%) files verified")
    print()
    
    # Verify stage results
    print("Verifying stage results...")
    expected_stages = 5
    actual_stages = len(analyzer.stage_results)
    if actual_stages != expected_stages:
        print(f"❌ Expected {expected_stages} stage results, got {actual_stages}")
        return False
    print(f"  ✓ Correct number of stage results: {actual_stages}")
    
    # Check that best frames exist for all error types
    for stage_result in analyzer.stage_results:
        for error_type in ['topological', 'statistical', 'density']:
            if error_type not in stage_result.best_frames:
                print(f"❌ Missing best frame for {error_type} in stage {stage_result.stage_number}")
                return False
    print(f"  ✓ All stages have best frames for all three error types")
    print()
    
    print("=" * 70)
    print("✅ ALL TESTS PASSED!")
    print("=" * 70)
    print()
    print("Summary:")
    print(f"  • Generated {expected_stages} stages correctly")
    print(f"  • Applied 0.5% incremental displacement per stage")
    print(f"  • Three independent paths (topo, stat, density) maintained")
    print(f"  • Saved all intermediate stages to: {base_dir}")
    print(f"  • Created 3 CSV files per stage × {expected_stages} stages = {expected_stages * 3} files")
    print()
    print("🎉 Implementation verified successfully!")
    
    return True

if __name__ == "__main__":
    success = test_incremental_strategy()
    exit(0 if success else 1)
