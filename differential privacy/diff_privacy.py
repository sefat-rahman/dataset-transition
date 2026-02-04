#!/usr/bin/env python3
"""
TDA Privacy Analysis - Main Entry Point
======================================

This is the ONLY file you need to run to start the TDA privacy analysis system.

Usage:
    python diff_privacy.py

The system will automatically:
1. Find all CSV files in the data/ folder
2. Run sequential displacement analysis (1%, 2.5%, 5%, 10%, 15%, 20%)
3. Generate comprehensive visualizations
4. Save all results to the results/ folder

This file orchestrates the entire modular system but keeps it simple to start.
"""

from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy import AnalysisConfig
import os
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for automatic saving


def main():
    """
    Main entry point for TDA Privacy Analysis System
    
    This function:
    1. Discovers available datasets
    2. Configures the analysis system with incremental displacement strategy
    3. Runs analysis on each dataset
    4. Generates comprehensive visualizations
    """
    
    print("🔒 TDA PRIVACY ANALYSIS SYSTEM")
    print("=" * 50)
    print("📋 Pareto Optimization with Adaptive Refinement")
    print()
    
    # Configuration - Simplified Pareto Approach
    print("⚙️  System Configuration:")
    
    # Define the target displacement percentages
    target_displacements = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
    stage_increment = 0.5  # Build up in 0.5% increments
    iterations_per_stage = 10  # Iterations per 0.5% stage (reduced from 15)
    
    config = AnalysisConfig(
        k_neighbors=5,                          # Number of neighbors for perturbation
        target_displacements=target_displacements,  # Target displacement levels
        stage_increment=stage_increment,        # Increment per stage (0.5%)
        iterations_per_stage=iterations_per_stage,  # 10 iterations per stage
        save_visualizations=True,               # Save all visualizations
        save_all_stages=False,                  # Save only final stages
        direction_method='uniform',             # Uniform random directions
        random_state=42,                        # Random seed for reproducibility
        enable_coverage_objective=False,        # Use Pareto optimization instead
        run_benchmark_first=False,              # No benchmarking needed
    )
    
    print(f"   • Target displacements: {config.target_displacements}%")
    print(f"   • Stage increment: {config.stage_increment}%")
    print(f"   • Iterations per stage: {config.iterations_per_stage}")
    print(f"   • Optimization: Pareto front + adaptive refinement")
    print(f"   • Refinement: 50% of deficit for underperformers")
    print(f"   • k-neighbors: {config.k_neighbors}")
    print()
    
    # Show stage breakdown for each target
    print("   📊 Stage Breakdown:")
    for target in config.target_displacements:
        num_stages = config.get_num_stages_for_target(target)
        total_iterations = num_stages * config.iterations_per_stage
        print(f"      {target:5.1f}% → {num_stages:2d} stages × {config.iterations_per_stage} iterations = {total_iterations} total")
    print()
    
    # Check for data directory
    data_dir = "data"
    if not os.path.exists(data_dir):
        print(f"❌ Data directory '{data_dir}' not found!")
        print("   Please create a 'data/' folder and add CSV datasets.")
        print("   Example: data/random.csv, data/star.csv")
        return False
    
    # Find available datasets
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    
    if not csv_files:
        print(f"❌ No CSV files found in '{data_dir}' directory!")
        print("   Please add CSV datasets to the 'data/' folder.")
        return False
    
    print(f"📂 Found {len(csv_files)} dataset(s):")
    for i, csv_file in enumerate(csv_files, 1):
        print(f"   {i}. {csv_file}")
    print()
    
    # Create a single analyzer for all datasets
    print("🔄 Creating Pareto-based Analyzer...")
    analyzer = TDAPrivacyAnalyzer(config)
    
    # Process all datasets with incremental displacement
    print("🚀 Starting incremental displacement analysis for all datasets...")
    print(f"   Strategy: Build up to each target in {config.stage_increment}% increments")
    results = analyzer.run_sequential_analysis_for_all_datasets(data_dir)
    
    # Count successful analyses
    successful_analyses = sum(1 for success in results.values() if success)
    
    print("\n" + "=" * 60)
    print("📊 DATASET PROCESSING SUMMARY")
    print("=" * 60)
    
    for dataset_name, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"   {dataset_name}: {status}")
    
    print()
    
    # Summary
    print("=" * 50)
    print("🎉 ANALYSIS COMPLETE!")
    print("=" * 50)
    print(f"📊 Successfully processed: {successful_analyses}/{len(csv_files)} datasets")
    print(f"📁 Results saved to: result/ folder")
    print()
    
    if successful_analyses > 0:
        print("🎨 Generated Sequential Displacement Results:")
        print(f"📁 Main results directory: {config.output_dir}/")
        
        # Show displacement folders created
        print(f"📂 Displacement folders created:")
        for displacement in config.displacement_sequence:
            displacement_dir = f"{config.output_dir}/displacement_{displacement:.1f}%"
            if os.path.exists(displacement_dir):
                csv_count = len([f for f in os.listdir(displacement_dir) if f.endswith('.csv')])
                png_count = len([f for f in os.listdir(displacement_dir) if f.endswith('.png')])
                print(f"   • displacement_{displacement:.1f}%/ ({csv_count} CSV files, {png_count} visualizations)")
        
        print()
        print("🔍 For each displacement percentage, you'll find:")
        print("   • Modified dataset CSV files")
        print("   • Comprehensive analysis visualizations")
        print("   • Individual comparison plots")
        print("   • Summary progression visualizations")
        
        print()
        print("📈 Sequential displacement progression:")
        for i, displacement in enumerate(config.displacement_sequence):
            stage = i + 1
            if i == 0:
                print(f"   Stage {stage}: Original → {displacement:.1f}% displacement")
            else:
                prev_disp = config.displacement_sequence[i-1]
                print(f"   Stage {stage}: {prev_disp:.1f}% → {displacement:.1f}% displacement")
    
    return successful_analyses > 0


if __name__ == "__main__":
    """
    Entry point when running this script directly
    """
    print("Starting TDA Privacy Analysis System...")
    print()
    
    success = main()
    
    if success:
        print("✨ System completed successfully!")
        print("   Check the result/ folder for all generated visualizations.")
    else:
        print("⚠️  System encountered issues. Please check the messages above.")
    
    print("\n" + "=" * 50)
    print("Thank you for using TDA Privacy Analysis System!")