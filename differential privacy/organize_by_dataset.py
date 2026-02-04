#!/usr/bin/env python3
"""
Simple script to organize comprehensive visualizations by dataset
Creates separate folders for each dataset and copies all displacement images
"""

import os
import shutil
from pathlib import Path

def organize_visualizations_by_dataset():
    """Copy visualizations into dataset-specific folders"""
    
    print("📁 ORGANIZING VISUALIZATIONS BY DATASET")
    print("=" * 50)
    
    # Source and destination directories
    source_dir = "results/frames"
    dest_base_dir = "result_comparison"
    
    # Create base directory if it doesn't exist
    os.makedirs(dest_base_dir, exist_ok=True)
    
    # Get all comprehensive visualization files
    if not os.path.exists(source_dir):
        print(f"❌ Source directory '{source_dir}' not found!")
        return
    
    # Find all comprehensive visualization files
    viz_files = [f for f in os.listdir(source_dir) if f.endswith('_comprehensive.png')]
    
    if not viz_files:
        print(f"❌ No comprehensive visualization files found in '{source_dir}'!")
        return
    
    print(f"📊 Found {len(viz_files)} comprehensive visualizations")
    
    # Group files by dataset
    datasets = {}
    for file in viz_files:
        # Extract dataset name (everything before the first displacement percentage)
        parts = file.split('_')
        # Handle dataset names with underscores (like slant_down, v_lines, etc.)
        dataset_name = None
        for i in range(len(parts)):
            if parts[i].replace('.', '').replace('%', '').replace('comprehensive', '').replace('png', '').strip():
                # Check if this part looks like a percentage (contains digits followed by %)
                potential_pct = '_'.join(parts[i:])
                if any(char.isdigit() for char in parts[i]) and '%' in potential_pct:
                    dataset_name = '_'.join(parts[:i])
                    break
        
        if not dataset_name:
            # Fallback: assume dataset name is everything except last 2 parts
            dataset_name = '_'.join(parts[:-2])
        
        if dataset_name not in datasets:
            datasets[dataset_name] = []
        datasets[dataset_name].append(file)
    
    # Create folders and copy files for each dataset
    total_copied = 0
    for dataset_name, files in datasets.items():
        print(f"\n📂 Processing dataset: {dataset_name}")
        
        # Create dataset folder
        dataset_dir = os.path.join(dest_base_dir, dataset_name)
        os.makedirs(dataset_dir, exist_ok=True)
        
        # Copy all files for this dataset
        for file in sorted(files):
            source_path = os.path.join(source_dir, file)
            dest_path = os.path.join(dataset_dir, file)
            
            try:
                shutil.copy2(source_path, dest_path)
                print(f"  ✅ Copied: {file}")
                total_copied += 1
            except Exception as e:
                print(f"  ❌ Failed to copy {file}: {e}")
    
    print(f"\n" + "=" * 50)
    print(f"🎉 ORGANIZATION COMPLETE!")
    print(f"📊 Total datasets: {len(datasets)}")
    print(f"📁 Total files copied: {total_copied}")
    print(f"📂 Results saved in: {dest_base_dir}/")
    
    # Show summary of what was created
    print(f"\n📋 Dataset folders created:")
    for dataset_name, files in datasets.items():
        print(f"  • {dataset_name}: {len(files)} visualizations")

if __name__ == "__main__":
    organize_visualizations_by_dataset()