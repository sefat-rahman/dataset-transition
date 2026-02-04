#!/usr/bin/env python3
"""
Random Perturbation Script for TDA Privacy Analysis
====================================================

This script applies random perturbations to the big_slant dataset
without any error checking or optimization. It simply:
1. Loads the big_slant dataset
2. Applies random displacement to all points
3. Saves the perturbed data as CSV
4. Generates comprehensive visualizations

The displacement is purely random (uniform directions) with configurable magnitudes.
"""

import numpy as np
import pandas as pd
import os
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

from tda_privacy.analysis import TopologyAnalyzer, StatisticsAnalyzer, DensityAnalyzer
from tda_privacy.core import DataLoader


def apply_random_perturbation(data: np.ndarray, displacement_percent: float) -> np.ndarray:
    """
    Apply random perturbation to data points.
    
    Args:
        data: Original data (N x 2 numpy array)
        displacement_percent: Target displacement as percentage of data range
        
    Returns:
        Perturbed data (N x 2 numpy array)
    """
    # Calculate data range for scaling
    data_range = np.ptp(data, axis=0)  # Range in each dimension
    scale = np.min(data_range[data_range > 0])  # Use minimum non-zero range
    
    # Calculate target displacement distance
    target_displacement = (displacement_percent / 100.0) * scale
    
    # Generate random angles for each point
    num_points = len(data)
    angles = np.random.uniform(0, 2 * np.pi, num_points)
    
    # Generate random displacement magnitudes (uniform distribution)
    # Each point gets displaced by the target amount in a random direction
    magnitudes = np.full(num_points, target_displacement)
    
    # Convert to x, y displacements
    dx = magnitudes * np.cos(angles)
    dy = magnitudes * np.sin(angles)
    
    # Apply displacement
    perturbed_data = data.copy()
    perturbed_data[:, 0] += dx
    perturbed_data[:, 1] += dy
    
    return perturbed_data


def create_comprehensive_visualization(original_data: np.ndarray, perturbed_data: np.ndarray,
                                      displacement_percent: float, output_path: str):
    """
    Create a comprehensive visualization comparing original and perturbed data.
    
    Args:
        original_data: Original dataset
        perturbed_data: Perturbed dataset
        displacement_percent: Displacement percentage used
        output_path: Path to save the visualization
    """
    # Initialize analyzers
    stats_analyzer = StatisticsAnalyzer()
    topology_analyzer = TopologyAnalyzer(max_dimension=1)
    density_analyzer = DensityAnalyzer(grid_size=50)
    
    # Analyze original data
    print("  Analyzing original data...")
    original_stats = stats_analyzer.compute_statistical_properties(original_data)
    original_diagram = topology_analyzer.compute_persistent_diagram(original_data)
    original_density = density_analyzer.compute_density_map(original_data)
    
    # Analyze perturbed data
    print("  Analyzing perturbed data...")
    perturbed_stats = stats_analyzer.compute_statistical_properties(perturbed_data)
    perturbed_diagram = topology_analyzer.compute_persistent_diagram(perturbed_data)
    perturbed_density = density_analyzer.compute_density_map(perturbed_data)
    
    # Create figure
    print("  Creating visualization...")
    fig = plt.figure(figsize=(18, 14))
    
    # Row 1: Original Data Analysis
    # Original scatter plot
    ax1 = plt.subplot(3, 3, 1)
    ax1.scatter(original_data[:, 0], original_data[:, 1], alpha=0.7, s=30, c='blue')
    ax1.set_title('Original Data')
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.grid(True, alpha=0.3)
    
    stats_text = f"Mean: ({original_stats.x_mean:.2f}, {original_stats.y_mean:.2f})\n"
    stats_text += f"Std: ({original_stats.x_std:.2f}, {original_stats.y_std:.2f})\n"
    stats_text += f"Corr: {original_stats.correlation:.4f}"
    ax1.text(0.02, 0.98, stats_text, transform=ax1.transAxes, fontsize=8,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Original persistence diagram
    ax2 = plt.subplot(3, 3, 2)
    if hasattr(original_diagram, 'h0') and len(original_diagram.h0) > 0:
        ax2.scatter(original_diagram.h0[:, 0], original_diagram.h0[:, 1], 
                   c='red', s=30, alpha=0.7, label='H0 (CC)')
    if hasattr(original_diagram, 'h1') and len(original_diagram.h1) > 0:
        ax2.scatter(original_diagram.h1[:, 0], original_diagram.h1[:, 1], 
                   c='green', s=30, alpha=0.7, label='H1 (Loops)')
    
    max_val = max(ax2.get_xlim()[1], ax2.get_ylim()[1]) if ax2.get_xlim()[1] > 0 else 10
    ax2.plot([0, max_val], [0, max_val], 'k--', alpha=0.5)
    ax2.set_title('Original Persistence Diagram')
    ax2.set_xlabel('Birth')
    ax2.set_ylabel('Death')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Original density map
    ax3 = plt.subplot(3, 3, 3)
    im1 = ax3.imshow(original_density, cmap='Blues', origin='lower', aspect='auto')
    ax3.set_title('Original Density Map')
    ax3.set_xlabel('X Grid')
    ax3.set_ylabel('Y Grid')
    plt.colorbar(im1, ax=ax3, fraction=0.046, pad=0.04)
    
    # Row 2: Perturbed Data Analysis
    # Perturbed scatter plot
    ax4 = plt.subplot(3, 3, 4)
    ax4.scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.7, s=30, c='red')
    ax4.set_title('Perturbed Data (Random)')
    ax4.set_xlabel('X')
    ax4.set_ylabel('Y')
    ax4.grid(True, alpha=0.3)
    
    perturbed_stats_text = f"Mean: ({perturbed_stats.x_mean:.2f}, {perturbed_stats.y_mean:.2f})\n"
    perturbed_stats_text += f"Std: ({perturbed_stats.x_std:.2f}, {perturbed_stats.y_std:.2f})\n"
    perturbed_stats_text += f"Corr: {perturbed_stats.correlation:.4f}"
    ax4.text(0.02, 0.98, perturbed_stats_text, transform=ax4.transAxes, fontsize=8,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Perturbed persistence diagram
    ax5 = plt.subplot(3, 3, 5)
    if hasattr(perturbed_diagram, 'h0') and len(perturbed_diagram.h0) > 0:
        ax5.scatter(perturbed_diagram.h0[:, 0], perturbed_diagram.h0[:, 1], 
                   c='red', s=30, alpha=0.7, label='H0 (CC)')
    if hasattr(perturbed_diagram, 'h1') and len(perturbed_diagram.h1) > 0:
        ax5.scatter(perturbed_diagram.h1[:, 0], perturbed_diagram.h1[:, 1], 
                   c='green', s=30, alpha=0.7, label='H1 (Loops)')
    
    max_val = max(ax5.get_xlim()[1], ax5.get_ylim()[1]) if ax5.get_xlim()[1] > 0 else 10
    ax5.plot([0, max_val], [0, max_val], 'k--', alpha=0.5)
    ax5.set_title('Perturbed Persistence Diagram')
    ax5.set_xlabel('Birth')
    ax5.set_ylabel('Death')
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # Perturbed density map
    ax6 = plt.subplot(3, 3, 6)
    im2 = ax6.imshow(perturbed_density, cmap='Reds', origin='lower', aspect='auto')
    ax6.set_title('Perturbed Density Map')
    ax6.set_xlabel('X Grid')
    ax6.set_ylabel('Y Grid')
    plt.colorbar(im2, ax=ax6, fraction=0.046, pad=0.04)
    
    # Row 3: Comparison
    # Displacement visualization
    ax7 = plt.subplot(3, 3, 7)
    max_points = min(len(original_data), 300)
    step = max(1, len(original_data) // max_points)
    for i in range(0, len(original_data), step):
        ax7.plot([original_data[i, 0], perturbed_data[i, 0]], 
                [original_data[i, 1], perturbed_data[i, 1]], 
                'gray', alpha=0.3, linewidth=0.5)
    
    ax7.scatter(original_data[:, 0], original_data[:, 1], alpha=0.6, s=20, c='blue', label='Original')
    ax7.scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.6, s=20, c='red', label='Perturbed')
    ax7.set_title('Displacement Visualization')
    ax7.set_xlabel('X')
    ax7.set_ylabel('Y')
    ax7.legend()
    ax7.grid(True, alpha=0.3)
    
    # Quantitative comparison
    ax8 = plt.subplot(3, 3, 8)
    ax8.axis('off')
    
    mean_change_x = abs(perturbed_stats.x_mean - original_stats.x_mean)
    mean_change_y = abs(perturbed_stats.y_mean - original_stats.y_mean)
    std_change_x = abs(perturbed_stats.x_std - original_stats.x_std)
    std_change_y = abs(perturbed_stats.y_std - original_stats.y_std)
    corr_change = abs(perturbed_stats.correlation - original_stats.correlation)
    
    stats_comparison = f"Statistical Changes\n"
    stats_comparison += f"X Mean: Δ{mean_change_x:.3f}\n"
    stats_comparison += f"Y Mean: Δ{mean_change_y:.3f}\n"
    stats_comparison += f"X Std: Δ{std_change_x:.3f}\n"
    stats_comparison += f"Y Std: Δ{std_change_y:.3f}\n"
    stats_comparison += f"Correlation: Δ{corr_change:.4f}\n\n"
    
    h0_cycles_orig = len(original_diagram.h0) if hasattr(original_diagram, 'h0') else 0
    h1_cycles_orig = len(original_diagram.h1) if hasattr(original_diagram, 'h1') else 0
    h0_cycles_pert = len(perturbed_diagram.h0) if hasattr(perturbed_diagram, 'h0') else 0
    h1_cycles_pert = len(perturbed_diagram.h1) if hasattr(perturbed_diagram, 'h1') else 0
    
    topo_comparison = f"Topological Changes\n"
    topo_comparison += f"H0 cycles: {h0_cycles_orig}→{h0_cycles_pert}\n"
    topo_comparison += f"H1 cycles: {h1_cycles_orig}→{h1_cycles_pert}\n\n"
    
    density_change = np.mean(np.abs(perturbed_density - original_density))
    density_comparison = f"Density change: {density_change:.1f}"
    
    comparison_text = stats_comparison + topo_comparison + density_comparison
    ax8.text(0.05, 0.95, comparison_text, transform=ax8.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))
    ax8.set_title('Quantitative Comparison')
    
    # Displacement analysis
    ax9 = plt.subplot(3, 3, 9)
    ax9.axis('off')
    
    displacements = np.sqrt(np.sum((perturbed_data - original_data) ** 2, axis=1))
    
    displacement_text = f"Displacement Statistics\n\n"
    displacement_text += f"Mean: {np.mean(displacements):.4f}\n"
    displacement_text += f"Max: {np.max(displacements):.4f}\n"
    displacement_text += f"Min: {np.min(displacements):.4f}\n"
    displacement_text += f"Std: {np.std(displacements):.4f}\n"
    displacement_text += f"Total: {np.sum(displacements):.2f}\n\n"
    displacement_text += f"Points displaced:\n"
    displacement_text += f"Avg distance: {np.mean(displacements):.4f}"
    
    ax9.text(0.05, 0.95, displacement_text, transform=ax9.transAxes, fontsize=10,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
    ax9.set_title('Displacement Analysis')
    
    plt.suptitle(f'Random Perturbation Analysis: big_slant - {displacement_percent:.1f}% Displacement', 
                fontsize=16, y=0.98)
    plt.tight_layout()
    
    # Save the plot
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150, format='png')
    plt.close()
    plt.clf()
    
    print(f"  Saved visualization: {os.path.basename(output_path)}")


def main():
    """
    Main function to run random perturbation on big_slant dataset.
    """
    print("=" * 70)
    print("RANDOM PERTURBATION - BIG SLANT DATASET")
    print("=" * 70)
    print()
    
    # Configuration
    dataset_name = "big_slant"
    dataset_path = "data/big_slant.csv"
    output_dir = "results_random"
    
    # Target displacement percentages
    target_displacements = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
    
    print(f"Dataset: {dataset_name}")
    print(f"Target displacements: {target_displacements}%")
    print(f"Output directory: {output_dir}/")
    print()
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if dataset exists
    if not os.path.exists(dataset_path):
        print(f"❌ Dataset not found: {dataset_path}")
        return
    
    # Load data
    print("Loading dataset...")
    try:
        data_loader = DataLoader()
        df = data_loader.load_csv(dataset_path)
        original_data = df.to_numpy()
        print(f"  Loaded {len(original_data)} points")
        print()
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Process each displacement level
    for i, displacement_pct in enumerate(target_displacements, 1):
        print(f"[{i}/{len(target_displacements)}] Processing {displacement_pct:.1f}% displacement...")
        
        # Create output directory for this displacement
        displacement_dir = f"{output_dir}/displacement_{displacement_pct:.1f}%"
        os.makedirs(displacement_dir, exist_ok=True)
        
        try:
            # Apply random perturbation
            print(f"  Applying random perturbation...")
            perturbed_data = apply_random_perturbation(original_data, displacement_pct)
            
            # Calculate actual displacement achieved
            displacements = np.sqrt(np.sum((perturbed_data - original_data) ** 2, axis=1))
            mean_displacement = np.mean(displacements)
            print(f"  Mean displacement: {mean_displacement:.4f}")
            
            # Save perturbed data to CSV
            csv_path = f"{displacement_dir}/{dataset_name}_{displacement_pct:.1f}%_random.csv"
            df = pd.DataFrame(perturbed_data, columns=['x', 'y'])
            df.to_csv(csv_path, index=False)
            print(f"  Saved CSV: {os.path.basename(csv_path)}")
            
            # Create comprehensive visualization
            viz_path = f"{displacement_dir}/{dataset_name}_{displacement_pct:.1f}%_random_comprehensive.png"
            create_comprehensive_visualization(
                original_data, perturbed_data, displacement_pct, viz_path
            )
            
            print(f"  ✅ Completed {displacement_pct:.1f}%")
            print()
            
        except Exception as e:
            print(f"  ❌ Error processing {displacement_pct:.1f}%: {e}")
            import traceback
            traceback.print_exc()
            print()
            continue
    
    print("=" * 70)
    print("RANDOM PERTURBATION COMPLETE!")
    print("=" * 70)
    print(f"\nAll results saved to: {output_dir}/")
    print(f"   - CSV files with randomly perturbed data")
    print(f"   - Comprehensive visualizations for each displacement level")
    print()
    print("Note: This uses pure random perturbation without error optimization")
    print()


if __name__ == "__main__":
    main()
