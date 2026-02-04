"""
TDA Privacy Analysis for Breast Cancer Wisconsin Dataset

This script applies the Pareto optimization + adaptive refinement framework
to the breast_cancer_wisconsin dataset using radius_mean and texture_mean attributes.

Results are stored in: results_breast_cancer/
"""

import os
import sys
import pandas as pd
import numpy as np
from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer


def prepare_breast_cancer_data():
    """
    Load breast cancer dataset and extract radius_mean and texture_mean columns.
    
    Returns:
        str: Path to the prepared CSV file (just 2 columns)
    """
    print("=" * 70)
    print("PREPARING BREAST CANCER WISCONSIN DATASET")
    print("=" * 70)
    
    # Load original dataset
    input_file = "Dataset/breast_cancer_wisconsin.csv"
    df = pd.read_csv(input_file)
    
    print(f"\nOriginal dataset:")
    print(f"  File: {input_file}")
    print(f"  Shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")
    
    # Extract radius_mean and texture_mean
    if 'radius_mean' not in df.columns or 'texture_mean' not in df.columns:
        raise ValueError("Dataset must contain 'radius_mean' and 'texture_mean' columns")
    
    # Create 2-column dataset
    df_selected = df[['radius_mean', 'texture_mean']].copy()
    
    # Rename columns to x and y for consistency
    df_selected.columns = ['x', 'y']
    
    # Remove any rows with missing values
    df_selected = df_selected.dropna()
    
    print(f"\nPrepared dataset:")
    print(f"  Attributes: radius_mean (x), texture_mean (y)")
    print(f"  Data points: {len(df_selected)}")
    print(f"  X range: [{df_selected['x'].min():.2f}, {df_selected['x'].max():.2f}]")
    print(f"  Y range: [{df_selected['y'].min():.2f}, {df_selected['y'].max():.2f}]")
    
    # Create data directory if it doesn't exist
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    # Save prepared dataset
    output_file = os.path.join(data_dir, "breast_cancer_2d.csv")
    df_selected.to_csv(output_file, index=False)
    
    print(f"\n✓ Saved prepared dataset: {output_file}")
    
    return output_file


def run_breast_cancer_analysis():
    """
    Run complete TDA privacy analysis on breast cancer dataset.
    """
    print("\n" + "=" * 70)
    print("BREAST CANCER WISCONSIN - TDA PRIVACY ANALYSIS")
    print("=" * 70)
    
    # Prepare data
    data_file = prepare_breast_cancer_data()
    
    # Configuration for breast cancer analysis
    config = AnalysisConfig(
        target_displacements=[1.0, 2.5, 5.0, 10.0],  # Multiple displacement targets
        stage_increment=0.5,                          # Incremental 0.5% steps
        iterations_per_stage=10,                      # 10 trials per stage
        k_neighbors=5,                                # k-nearest neighbors for perturbation
        max_homology_dimension=1,                     # Compute H0 and H1
        grid_size=50,                                 # Density grid resolution
        output_dir="results_breast_cancer",           # Separate output folder
        save_visualizations=True,                     # Generate comprehensive visualizations
        save_all_stages=False,                        # Only save final targets (not intermediate)
        random_state=42,                              # Reproducibility
        direction_method='uniform',                   # Uniform random directions
        enable_coverage_objective=False,              # Use Pareto optimization
        run_benchmark_first=False                     # No direct jump benchmark
    )
    
    print("\nAnalysis Configuration:")
    print(f"  Dataset: {data_file}")
    print(f"  Output directory: {config.output_dir}")
    print(f"  Target displacements: {config.target_displacements}%")
    print(f"  Stage increment: {config.stage_increment}%")
    print(f"  Iterations per stage: {config.iterations_per_stage}")
    print(f"  Optimization: Pareto front + adaptive refinement")
    print(f"  Three paths: topological, statistical, density")
    
    # Create output directory
    if not os.path.exists(config.output_dir):
        os.makedirs(config.output_dir)
        print(f"\n✓ Created output directory: {config.output_dir}/")
    
    # Initialize analyzer
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Load data
    print(f"\nLoading data from: {data_file}")
    if not analyzer.load_and_initialize(data_file):
        print("ERROR: Failed to load data!")
        return False
    
    # Run complete analysis
    print("\n" + "=" * 70)
    print("STARTING ANALYSIS")
    print("=" * 70)
    
    try:
        analyzer.run_complete_analysis()
        
        print("\n" + "=" * 70)
        print("ANALYSIS COMPLETED SUCCESSFULLY")
        print("=" * 70)
        
        # Display results summary
        display_results_summary(config.output_dir)
        
        return True
        
    except Exception as e:
        print(f"\nERROR during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False


def display_results_summary(output_dir: str):
    """
    Display summary of generated results.
    
    Args:
        output_dir: Output directory path
    """
    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    
    # Check for ANALYSIS_SUMMARY.csv
    summary_file = os.path.join(output_dir, "ANALYSIS_SUMMARY.csv")
    if os.path.exists(summary_file):
        print(f"\n✓ Analysis Summary: {summary_file}")
        
        # Load and display summary
        df_summary = pd.read_csv(summary_file)
        print(f"\n  Stages tracked: {len(df_summary)}")
        print(f"  Columns: {list(df_summary.columns)}")
        
        # Show final stages for each target
        print("\n  Final Stage Results:")
        
        # Group by target and show last stage of each
        targets = df_summary['Stage_%'].unique()
        targets_sorted = sorted([t for t in targets if t >= 1.0])  # Filter out intermediate stages, show only final targets
        
        for target in targets_sorted:
            df_target = df_summary[df_summary['Stage_%'] == target]
            if len(df_target) > 0:
                row = df_target.iloc[-1]  # Last entry for this target
                print(f"\n    Target {target:.1f}%:")
                print(f"      Mean Displacement: {row.get('MeanDisp_%', 'N/A'):.2f}%")
                print(f"      Median Displacement: {row.get('MedianDisp_%', 'N/A'):.2f}%")
                print(f"      Coverage (50%): {row.get('Coverage_50%', 'N/A'):.1f}%")
                print(f"      Topological Error: {row.get('Error_Topological', 'N/A'):.6f}")
                print(f"      Statistical Error: {row.get('Error_Statistical', 'N/A'):.6f}")
                print(f"      Density Error: {row.get('Error_Density', 'N/A'):.6f}")
    
    # Check for displacement folders
    print(f"\n✓ Displacement Results:")
    displacement_dirs = []
    for item in os.listdir(output_dir):
        item_path = os.path.join(output_dir, item)
        if os.path.isdir(item_path) and item.startswith("displacement_"):
            displacement_dirs.append(item)
    
    displacement_dirs.sort()
    
    for disp_dir in displacement_dirs:
        disp_path = os.path.join(output_dir, disp_dir)
        
        # Count CSV files and PNG files
        csv_files = [f for f in os.listdir(disp_path) if f.endswith('.csv')]
        png_files = [f for f in os.listdir(disp_path) if f.endswith('.png')]
        
        print(f"    • {disp_dir}/ ({len(csv_files)} CSV files, {len(png_files)} visualizations)")
    
    print(f"\n✓ All results saved to: {output_dir}/")
    print("\nFiles generated:")
    print(f"  • ANALYSIS_SUMMARY.csv - Metrics for all incremental stages")
    print(f"  • displacement_X.X%/ - Final target results (CSV + visualizations)")
    print(f"      - topological.csv - Perturbed data (topological optimization)")
    print(f"      - statistical.csv - Perturbed data (statistical optimization)")
    print(f"      - density.csv - Perturbed data (density optimization)")
    print(f"      - *_comprehensive.png - Full visualization (3x5 grid)")
    
    print("\n" + "=" * 70)
    print("BREAST CANCER ANALYSIS COMPLETE!")
    print("=" * 70)
    print(f"\nNext steps:")
    print(f"  1. Review ANALYSIS_SUMMARY.csv for displacement progression")
    print(f"  2. Check displacement_X.X%/ folders for final results")
    print(f"  3. View comprehensive visualizations (PNG files)")
    print(f"  4. Compare original vs perturbed data (CSV files)")


def main():
    """Main entry point."""
    success = run_breast_cancer_analysis()
    
    if success:
        print("\n✅ SUCCESS: Breast cancer dataset analysis completed!")
        return 0
    else:
        print("\n❌ FAILED: Analysis encountered errors")
        return 1


if __name__ == "__main__":
    sys.exit(main())
