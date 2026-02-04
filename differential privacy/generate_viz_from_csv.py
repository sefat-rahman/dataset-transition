#!/usr/bin/env python3
"""
Generate Comprehensive Visualizations from Existing CSV Files
Reads the displaced CSV files and creates comprehensive analysis plots
"""

from tda_privacy_analyzer import TDAPrivacyAnalyzer
from tda_privacy import AnalysisConfig
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')

def generate_visualizations_from_csv():
    """Generate comprehensive visualizations using existing CSV files"""
    
    print("🎨 COMPREHENSIVE VISUALIZATION GENERATOR FROM CSV")
    print("=" * 60)
    
    # Configuration
    displacement_sequence = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
    data_dir = "data"
    results_dir = "results"
    
    # Find original datasets
    if not os.path.exists(data_dir):
        print(f"❌ Data directory '{data_dir}' not found!")
        return False
    
    csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
    if not csv_files:
        print(f"❌ No CSV files found in '{data_dir}' directory!")
        return False
    
    print(f"📂 Found {len(csv_files)} datasets")
    print(f"🎯 Generating visualizations for displacements: {displacement_sequence}%")
    
    # Create a temporary analyzer just for the analysis components
    config = AnalysisConfig(displacement_sequence=displacement_sequence, direction_method='uniform')
    analyzer = TDAPrivacyAnalyzer(config)
    
    total_visualizations = 0
    successful_datasets = 0
    
    for i, csv_file in enumerate(csv_files, 1):
        dataset_name = os.path.splitext(csv_file)[0]
        original_path = os.path.join(data_dir, csv_file)
        
        print(f"\n[{i}/{len(csv_files)}] Processing: {dataset_name}")
        print("-" * 50)
        
        # Check which visualizations already exist
        existing_viz = []
        missing_viz = []
        
        for displacement in displacement_sequence:
            displacement_dir = f"{results_dir}/displacement_{displacement:.1f}%"
            viz_path = f"{displacement_dir}/{dataset_name}_{displacement:.1f}%_comprehensive.png"
            
            if os.path.exists(viz_path):
                existing_viz.append(displacement)
            else:
                missing_viz.append(displacement)
        
        if existing_viz:
            print(f"✅ Already have visualizations for: {existing_viz}%")
        
        if not missing_viz:
            print(f"✅ All visualizations already exist for {dataset_name}")
            successful_datasets += 1
            continue
        
        print(f"🎨 Creating visualizations for: {missing_viz}%")
        
        try:
            # Load original data
            if not os.path.exists(original_path):
                print(f"❌ Original file not found: {original_path}")
                continue
                
            original_df = pd.read_csv(original_path, index_col=0)  # Skip the index column
            original_data = original_df.values
            
            dataset_viz_count = 0
            
            # Process each missing displacement
            for displacement in missing_viz:
                displacement_dir = f"{results_dir}/displacement_{displacement:.1f}%"
                csv_path = f"{displacement_dir}/{dataset_name}_{displacement:.1f}%_displaced.csv"
                viz_path = f"{displacement_dir}/{dataset_name}_{displacement:.1f}%_comprehensive.png"
                
                if not os.path.exists(csv_path):
                    print(f"❌ Displaced CSV not found: {csv_path}")
                    continue
                
                # Load displaced data (no index column in displaced files)
                displaced_df = pd.read_csv(csv_path)
                displaced_data = displaced_df.values
                
                print(f"  📊 Creating {displacement:.1f}% displacement visualization...")
                
                # Generate visualization
                success = create_single_comprehensive_visualization(
                    original_data=original_data,
                    displaced_data=displaced_data,
                    dataset_name=dataset_name,
                    displacement_percent=displacement,
                    output_path=viz_path,
                    analyzer=analyzer
                )
                
                if success:
                    dataset_viz_count += 1
                    total_visualizations += 1
                    print(f"    ✅ Created: {displacement:.1f}%_comprehensive.png")
                else:
                    print(f"    ❌ Failed: {displacement:.1f}%_comprehensive.png")
            
            if dataset_viz_count > 0:
                successful_datasets += 1
                print(f"✅ Generated {dataset_viz_count} visualizations for {dataset_name}")
        
        except Exception as e:
            print(f"❌ Error processing {dataset_name}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 VISUALIZATION GENERATION COMPLETE")
    print(f"✅ Processed datasets: {successful_datasets}/{len(csv_files)}")
    print(f"🎨 Total visualizations created: {total_visualizations}")
    
    # Final count
    final_count = 0
    for displacement in displacement_sequence:
        displacement_dir = f"{results_dir}/displacement_{displacement:.1f}%"
        if os.path.exists(displacement_dir):
            viz_files = [f for f in os.listdir(displacement_dir) if f.endswith('_comprehensive.png')]
            final_count += len(viz_files)
            print(f"📊 {displacement:.1f}% displacement: {len(viz_files)} comprehensive visualizations")
    
    print(f"🎨 Total comprehensive visualizations available: {final_count}")
    
    return successful_datasets > 0

def create_single_comprehensive_visualization(original_data, displaced_data, dataset_name, 
                                            displacement_percent, output_path, analyzer):
    """Create a single comprehensive visualization"""
    
    try:
        import matplotlib.pyplot as plt
        import gc
        
        # Clear any existing plots
        plt.clf()
        plt.close('all')
        
        # Analyze both datasets
        original_stats = analyzer.stats_analyzer.compute_statistical_properties(original_data)
        displaced_stats = analyzer.stats_analyzer.compute_statistical_properties(displaced_data)
        
        original_diagram = analyzer.topology_analyzer.compute_persistent_diagram(original_data)
        displaced_diagram = analyzer.topology_analyzer.compute_persistent_diagram(displaced_data)
        
        original_density = analyzer.density_analyzer.compute_density_map(original_data)
        displaced_density = analyzer.density_analyzer.compute_density_map(displaced_data)
        
        # Create the comprehensive plot
        title = f"TDA Privacy Analysis: {dataset_name} - {displacement_percent:.1f}% Displacement"
        
        # Use the existing method
        analyzer._create_custom_comprehensive_plot(
            original_data=original_data,
            perturbed_data=displaced_data,
            original_stats=original_stats,
            perturbed_stats=displaced_stats,
            original_diagram=original_diagram,
            perturbed_diagram=displaced_diagram,
            original_density=original_density,
            perturbed_density=displaced_density,
            title=title,
            output_path=output_path
        )
        
        # Force cleanup
        gc.collect()
        return True
        
    except Exception as e:
        print(f"    Error creating visualization: {e}")
        return False

if __name__ == "__main__":
    success = generate_visualizations_from_csv()
    
    if success:
        print("\n✨ Comprehensive visualization generation completed!")
        print("📁 Check the results/displacement_X.X%/ folders for all comprehensive plots")
    else:
        print("\n⚠️ Visualization generation encountered issues")