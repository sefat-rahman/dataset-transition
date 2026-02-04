"""
Visualize display size progression for point addition.

Shows 3 scatterplots side by side:
1. Original points at original display size (8.0" × 4.5", 100%)
2. Original points at increased display size (10.0" × 5.625", 100%)  
3. Added points at increased display size (10.0" × 5.625", 125%)

Creates visualizations for:
- No optimization (final addition)
- Topology optimization
- Statistical optimization
- Density optimization
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import sys


def load_data(csv_path):
    """Load point data from CSV."""
    df = pd.read_csv(csv_path)
    return df[['x', 'y']].values


def create_progression_visualization(dataset_name, version_name, points_original, points_final, output_filename):
    """
    Create 3-scatterplot progression visualization.
    
    Args:
        dataset_name: Name of dataset
        version_name: Type of version (e.g., "Final Addition (No Opt)", "Topology Optimized")
        points_original: Original points (142 points)
        points_final: Final version points (177 points)
        output_filename: Output filename
    """
    
    # Display sizes
    size_original = 8.0
    size_increased = 10.0
    aspect_ratio = 16.0 / 9.0
    height_original = size_original / aspect_ratio
    height_increased = size_increased / aspect_ratio
    
    # Create figure
    fig = plt.figure(figsize=(24, 8))
    
    # Use absolute positioning for precise control
    # Plot 1: Original points, original size (smaller box)
    ax1 = fig.add_axes([0.05, 0.15, 0.20, 0.70])  # [left, bottom, width, height]
    
    # Plot 2: Original points, increased size (25% larger box)
    ax2 = fig.add_axes([0.32, 0.125, 0.25, 0.875])  # 25% larger
    
    # Plot 3: Final points, increased size (25% larger box)
    ax3 = fig.add_axes([0.64, 0.125, 0.25, 0.875])  # 25% larger
    
    # Plot 1: Original points at original display size
    ax1.scatter(points_original[:, 0], points_original[:, 1], 
               s=20, alpha=0.7, color='steelblue', 
               edgecolors='navy', linewidths=0.5)
    ax1.set_title(f'Original Points\nOriginal Display Size\n({len(points_original)} points)', 
                 fontsize=12, fontweight='bold', pad=10)
    ax1.set_xlabel(f'Display: {size_original:.1f}" × {height_original:.2f}" (16:9)', 
                  fontsize=10, fontweight='bold')
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.set_xlim(points_original[:, 0].min() - 5, points_original[:, 0].max() + 5)
    ax1.set_ylim(points_original[:, 1].min() - 5, points_original[:, 1].max() + 5)
    
    # Plot 2: Original points at increased display size
    ax2.scatter(points_original[:, 0], points_original[:, 1], 
               s=20, alpha=0.7, color='steelblue', 
               edgecolors='navy', linewidths=0.5)
    ax2.set_title(f'Original Points\nIncreased Display Size\n({len(points_original)} points)', 
                 fontsize=12, fontweight='bold', pad=10)
    ax2.set_xlabel(f'Display: {size_increased:.1f}" × {height_increased:.2f}" (16:9)', 
                  fontsize=10, fontweight='bold')
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.set_xlim(points_original[:, 0].min() - 5, points_original[:, 0].max() + 5)
    ax2.set_ylim(points_original[:, 1].min() - 5, points_original[:, 1].max() + 5)
    
    # Plot 3: Final points at increased display size
    ax3.scatter(points_final[:, 0], points_final[:, 1], 
               s=20, alpha=0.7, color='steelblue', 
               edgecolors='navy', linewidths=0.5)
    ax3.set_title(f'{version_name}\nIncreased Display Size\n({len(points_final)} points)', 
                 fontsize=12, fontweight='bold', pad=10)
    ax3.set_xlabel(f'Display: {size_increased:.1f}" × {height_increased:.2f}" (16:9)', 
                  fontsize=10, fontweight='bold')
    ax3.grid(True, alpha=0.3, linestyle='--')
    ax3.set_xlim(points_original[:, 0].min() - 5, points_original[:, 0].max() + 5)
    ax3.set_ylim(points_original[:, 1].min() - 5, points_original[:, 1].max() + 5)
    
    # Add arrows between plots to show progression
    # Arrow 1: Original -> Increased display
    fig.text(0.27, 0.55, '→\nSame Points\nLarger Display', 
            ha='center', va='center', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Arrow 2: Same display -> Added points
    fig.text(0.595, 0.55, '→\nAdd Points\nSame Display', 
            ha='center', va='center', fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
    
    # Main title
    fig.suptitle(f'{dataset_name.upper()}: Display Size Progression - {version_name}', 
                fontsize=14, fontweight='bold', y=0.98)
    
    return fig


def create_all_progressions(dataset_name):
    """Create progression visualizations for all versions."""
    
    data_dir = Path("data")
    addition_dir = Path("Result") / "POINT_ADDITION" / dataset_name
    
    # Check if directory exists
    if not addition_dir.exists():
        print(f"Error: Directory not found: {addition_dir}")
        print(f"Please run point addition first: python add_points.py {dataset_name} 5")
        return
    
    # Load original data
    original_csv = data_dir / f"{dataset_name}.csv"
    if not original_csv.exists():
        print(f"Error: Original dataset not found: {original_csv}")
        return
    
    original_points = load_data(original_csv)
    
    # Load all versions
    final_csv = addition_dir / "frame_034.csv"
    topo_csv = addition_dir / "final_addition_topo_opt.csv"
    stat_csv = addition_dir / "final_addition_stat_opt.csv"
    density_csv = addition_dir / "final_addition_density_opt.csv"
    
    # Check which files exist
    versions = []
    if final_csv.exists():
        versions.append(("No Optimization", load_data(final_csv), "progression_no_opt.png"))
    if topo_csv.exists():
        versions.append(("Topology Optimized", load_data(topo_csv), "progression_topo_opt.png"))
    if stat_csv.exists():
        versions.append(("Statistical Optimized", load_data(stat_csv), "progression_stat_opt.png"))
    if density_csv.exists():
        versions.append(("Density Optimized", load_data(density_csv), "progression_density_opt.png"))
    
    if not versions:
        print(f"Error: No addition results found for {dataset_name}")
        print(f"Please run: python add_points.py {dataset_name} 5")
        print(f"        and: python optimize_addition_final.py {dataset_name} 0.5 300")
        return
    
    print(f"\nCreating display size progression visualizations for {dataset_name}...")
    print("="*70)
    
    # Create visualization for each version
    for version_name, points_final, output_filename in versions:
        print(f"\nCreating: {version_name}")
        
        fig = create_progression_visualization(
            dataset_name, version_name, original_points, points_final, output_filename
        )
        
        # Save
        output_path = addition_dir / output_filename
        plt.savefig(output_path, dpi=150, bbox_inches='tight', pad_inches=0.3)
        print(f"  [OK] Saved: {output_path}")
        plt.close()
    
    print("\n" + "="*70)
    print(f"All progression visualizations saved to: {addition_dir}")
    print("="*70)
    
    # Summary
    print(f"\nCreated {len(versions)} progression visualizations:")
    for version_name, _, filename in versions:
        print(f"  - {filename}")


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python visualize_display_progression.py <dataset_name>")
        print("Example: python visualize_display_progression.py dino")
        print("\nThis creates 3-scatterplot progressions showing:")
        print("  1. Original points at original display size (8.0\")")
        print("  2. Original points at increased display size (10.0\")")
        print("  3. Final points at increased display size (10.0\")")
        print("\nCreates 4 visualizations:")
        print("  - No optimization")
        print("  - Topology optimized")
        print("  - Statistical optimized")
        print("  - Density optimized")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    create_all_progressions(dataset_name)


if __name__ == "__main__":
    main()
