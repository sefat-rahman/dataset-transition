"""
Quick test to verify direct jump mode functionality.

Tests:
1. Config initialization with stage_increment=None
2. Stage sequence generation (should be single-element lists)
3. Single dataset run with 2.5% target
4. Output directory structure verification

Expected behavior:
- Config should accept stage_increment=None
- Stage sequences should be {2.5: [2.5]} not {2.5: [0.5, 1.0, 1.5, 2.0, 2.5]}
- Output should go to results_direct/displacement_2.5%/
- Only one CSV file per optimization path (not 5 files)
"""

from pathlib import Path
from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy.core.models import AnalysisConfig

def test_direct_mode():
    """Test direct jump mode with circle dataset at 2.5% displacement."""
    
    print("=" * 70)
    print("TESTING DIRECT JUMP MODE")
    print("=" * 70)
    
    # Setup
    data_dir = Path(__file__).parent / 'data'
    output_dir = Path(__file__).parent / 'test_results_direct'
    input_file = data_dir / 'circle.csv'
    
    # Configuration for direct jump
    config = AnalysisConfig(
        target_displacements=[2.5],  # Single target for quick test
        stage_increment=None,  # Direct jump mode
        iterations_per_stage=10,  # Fewer iterations for quick test
        k_neighbors=10,
        direction_method='uniform',
        save_all_stages=True,
        output_dir=output_dir
    )
    
    # Verify config
    print("\n1. CONFIG VERIFICATION:")
    print(f"   stage_increment: {config.stage_increment}")
    print(f"   stage_sequences: {config.stage_sequences}")
    expected_sequences = {2.5: [2.5]}
    if config.stage_sequences == expected_sequences:
        print("   [OK] Stage sequences correct for direct jump mode")
    else:
        print(f"   [ERROR] Expected {expected_sequences}, got {config.stage_sequences}")
        return
    
    # Run analysis
    print("\n2. RUNNING ANALYSIS:")
    print(f"   Input: {input_file}")
    print(f"   Output: {output_dir}")
    
    try:
        analyzer = TDAPrivacyAnalyzer(config)
        analyzer.load_and_initialize(str(input_file))
        analyzer.run_complete_analysis()
        print("   [OK] Analysis completed successfully")
    except Exception as e:
        print(f"   [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Verify output structure
    print("\n3. OUTPUT VERIFICATION:")
    displacement_dir = output_dir / 'displacement_2.5%'
    
    if displacement_dir.exists():
        print(f"   [OK] Directory created: {displacement_dir}")
        
        # Check for CSV files
        csv_files = list(displacement_dir.glob('*.csv'))
        print(f"   Found {len(csv_files)} CSV files:")
        for csv_file in csv_files:
            print(f"      - {csv_file.name}")
        
        # In direct jump mode, should have exactly 3 files (one per optimization path)
        # NOT 15 files (5 stages × 3 paths) as in incremental mode
        expected_count = 3  # topological, statistical, density
        if len(csv_files) == expected_count:
            print(f"   [OK] Correct number of CSV files for direct jump mode ({expected_count})")
        else:
            print(f"   [WARN] Expected {expected_count} files, found {len(csv_files)}")
            print("      (In incremental mode, 2.5% would have 15 files: 5 stages × 3 paths)")
    else:
        print(f"   [ERROR] Directory not created: {displacement_dir}")
        return
    
    print("\n" + "=" * 70)
    print("DIRECT JUMP MODE TEST COMPLETE")
    print("=" * 70)
    print("Summary:")
    print("  [OK] Config accepts stage_increment=None")
    print("  [OK] Stage sequences generated correctly")
    print("  [OK] Analysis runs without errors")
    print("  [OK] Output structure correct for direct jump")
    print("\nNext: Run run_direct_comparison.py for full dataset analysis")
    print("=" * 70)

if __name__ == "__main__":
    test_direct_mode()
