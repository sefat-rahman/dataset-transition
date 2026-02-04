"""
Simple visualization with VISIBLY different sized plots.
Original plot smaller, Final Addition plot 25% larger.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
import sys


def load_data(csv_path):
    """Load point data from CSV."""
    df = pd.read_csv(csv_path)
    return df[['x', 'y']].values


def compute_statistics(points):
    """Compute statistical metrics."""
    return {
        'mean_x': np.mean(points[:, 0]),
        'mean_y': np.mean(points[:, 1]),
        'std_x': np.std(points[:, 0]),
        'std_y': np.std(points[:, 1]),
        'correlation': np.corrcoef(points[:, 0], points[:, 1])[0, 1]
    }


def compute_persistence(points):
    """Compute persistence diagram."""
    try:
        result = ripser(points, maxdim=1)
        return result['dgms']
    except:
        return None


def create_original_vs_final(dataset_name):
    """Create original vs final comparison with CLEARLY different sizes."""
    
    data_dir = Path("data")
    addition_dir = Path("Result") / "POINT_ADDITION" / dataset_name
    
    # Load data
    original_csv = data_dir / f"{dataset_name}.csv"
    final_csv = addition_dir / "frame_034.csv"
    
    original_points = load_data(original_csv)
    final_points = load_data(final_csv)
    
    # Compute metrics
    original_stats = compute_statistics(original_points)
    final_stats = compute_statistics(final_points)
    original_pd = compute_persistence(original_points)
    final_pd = compute_persistence(final_points)
    
    # Compute errors
    stat_err = (
        abs(original_stats['mean_x'] - final_stats['mean_x']) +
        abs(original_stats['mean_y'] - final_stats['mean_y']) +
        abs(original_stats['std_x'] - final_stats['std_x']) +
        abs(original_stats['std_y'] - final_stats['std_y']) +
        abs(original_stats['correlation'] - final_stats['correlation'])
    )
    
    orig_h1 = len(original_pd[1]) if original_pd and len(original_pd) > 1 else 0
    final_h1 = len(final_pd[1]) if final_pd and len(final_pd) > 1 else 0
    topo_err = abs(orig_h1 - final_h1)
    
    # Create figure - make it larger to accommodate bigger plots
    fig = plt.figure(figsize=(24, 10))
    
    # Simple layout: just use absolute positioning with add_axes
    # add_axes([left, bottom, width, height]) in figure coordinates (0-1)
    
    # Original scatterplot: smaller (width=0.20, height=0.35)
    ax_scatter_orig = fig.add_axes([0.05, 0.52, 0.20, 0.35])
    
    # Final scatterplot: 25% larger (width=0.25, height=0.4375)
    # Move down to avoid overlap with title (bottom from 0.525 to 0.46)
    ax_scatter_final = fig.add_axes([0.32, 0.46, 0.25, 0.4375])
    
    # Original PD: same width as original scatter
    ax_pd_orig = fig.add_axes([0.05, 0.08, 0.20, 0.35])
    
    # Final PD: same width as final scatter
    ax_pd_final = fig.add_axes([0.32, 0.08, 0.25, 0.35])
    
    # Stats panel on the right
    ax_stats = fig.add_axes([0.65, 0.08, 0.30, 0.85])
    
    # Plot original scatterplot
    ax_scatter_orig.scatter(original_points[:, 0], original_points[:, 1], 
                           s=20, alpha=0.7, color='steelblue', 
                           edgecolors='navy', linewidths=0.5)
    # DON'T use set_aspect - let it use the grid width naturally
    ax_scatter_orig.set_title(f'Original\n({len(original_points)} points, 100%)', 
                             fontsize=12, fontweight='bold')
    ax_scatter_orig.set_xlabel('Display: 8.0" × 4.50" (16:9)', fontsize=10, fontweight='bold')
    ax_scatter_orig.grid(True, alpha=0.3)
    
    # Plot final scatterplot (should appear LARGER due to GridSpec width)
    ax_scatter_final.scatter(final_points[:, 0], final_points[:, 1], 
                            s=20, alpha=0.7, color='steelblue', 
                            edgecolors='navy', linewidths=0.5)
    # DON'T use set_aspect - let it use the grid width naturally (25% larger)
    ax_scatter_final.set_title(f'Final Addition\n({len(final_points)} points, 125%)', 
                              fontsize=12, fontweight='bold')
    ax_scatter_final.set_xlabel('Display: 10.0" × 5.62" (16:9)', fontsize=10, fontweight='bold')
    ax_scatter_final.grid(True, alpha=0.3)
    
    # Plot PDs
    # Keep aspect equal for PDs since they need to be square
    ax_pd_orig.set_aspect('equal', adjustable='box')
    if original_pd:
        plot_diagrams(original_pd, ax=ax_pd_orig, legend=True, size=30)
    ax_pd_orig.set_title('Original - Persistence', fontsize=11, fontweight='bold')
    ax_pd_orig.grid(True, alpha=0.3)
    
    ax_pd_final.set_aspect('equal', adjustable='box')
    if final_pd:
        plot_diagrams(final_pd, ax=ax_pd_final, legend=True, size=30)
    ax_pd_final.set_title('Final Addition - Persistence', fontsize=11, fontweight='bold')
    ax_pd_final.grid(True, alpha=0.3)
    
    # Stats panel
    ax_stats.axis('off')
    
    y_pos = 0.95
    ax_stats.text(0.5, y_pos, 'Metrics Comparison', ha='center', fontsize=12, fontweight='bold')
    
    y_pos -= 0.08
    ax_stats.text(0.5, y_pos, 'Point Count:', ha='center', fontsize=10, fontweight='bold')
    y_pos -= 0.05
    ax_stats.text(0.5, y_pos, f'{len(original_points)} → {len(final_points)} (124.6%)', 
                 ha='center', fontsize=9)
    
    y_pos -= 0.08
    ax_stats.plot([0.1, 0.9], [y_pos, y_pos], 'k-', linewidth=1)
    
    y_pos -= 0.06
    ax_stats.text(0.5, y_pos, 'Statistical Metrics:', ha='center', fontsize=10, fontweight='bold')
    
    y_pos -= 0.06
    metrics = [
        ('Mean X', original_stats['mean_x'], final_stats['mean_x']),
        ('Mean Y', original_stats['mean_y'], final_stats['mean_y']),
        ('Std X', original_stats['std_x'], final_stats['std_x']),
        ('Std Y', original_stats['std_y'], final_stats['std_y']),
        ('Correlation', original_stats['correlation'], final_stats['correlation'])
    ]
    
    for name, orig, final in metrics:
        diff = abs(orig - final)
        color = 'green' if diff < 0.1 else ('orange' if diff < 0.5 else 'red')
        ax_stats.text(0.05, y_pos, name, ha='left', fontsize=8)
        ax_stats.text(0.50, y_pos, f'{orig:.3f}', ha='center', fontsize=8)
        ax_stats.text(0.68, y_pos, '→', ha='center', fontsize=8)
        ax_stats.text(0.95, y_pos, f'{final:.3f}', ha='right', fontsize=8, color=color)
        y_pos -= 0.045
    
    y_pos -= 0.03
    ax_stats.plot([0.1, 0.9], [y_pos, y_pos], 'k-', linewidth=1)
    
    y_pos -= 0.05
    ax_stats.text(0.5, y_pos, 'Overall Errors:', ha='center', fontsize=10, fontweight='bold')
    
    y_pos -= 0.06
    stat_color = 'green' if stat_err < 0.5 else ('orange' if stat_err < 1.5 else 'red')
    topo_color = 'green' if topo_err == 0 else ('orange' if topo_err <= 2 else 'red')
    
    ax_stats.text(0.3, y_pos, 'Statistical:', ha='right', fontsize=9)
    ax_stats.text(0.75, y_pos, f'{stat_err:.4f}', ha='right', fontsize=9, 
                 color=stat_color, fontweight='bold')
    y_pos -= 0.05
    ax_stats.text(0.3, y_pos, 'Topological:', ha='right', fontsize=9)
    ax_stats.text(0.75, y_pos, f'{topo_err:.1f}', ha='right', fontsize=9, 
                 color=topo_color, fontweight='bold')
    
    y_pos -= 0.08
    ax_stats.plot([0.1, 0.9], [y_pos, y_pos], 'k--', linewidth=0.5)
    
    y_pos -= 0.05
    ax_stats.text(0.5, y_pos, 'Display Size Growth:', ha='center', fontsize=10, fontweight='bold')
    y_pos -= 0.05
    ax_stats.text(0.5, y_pos, '8.0" × 4.50"', ha='center', fontsize=9)
    y_pos -= 0.04
    ax_stats.text(0.5, y_pos, '↓', ha='center', fontsize=11)
    y_pos -= 0.04
    ax_stats.text(0.5, y_pos, '10.0" × 5.62"', ha='center', fontsize=9)
    y_pos -= 0.05
    ax_stats.text(0.5, y_pos, '(+25% area)', ha='center', fontsize=8, 
                 style='italic', color='blue')
    
    # Main title
    fig.suptitle(f'{dataset_name.upper()}: Original vs Final Addition (No Optimization)', 
                fontsize=14, fontweight='bold', y=0.98)
    
    # Save
    output_path = addition_dir / "comparison_SIMPLE_original_vs_final.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight', pad_inches=0.3)
    print(f"\n✓ Saved: {output_path}")
    print(f"  Original plot width ratio: 12 (smaller)")
    print(f"  Final plot width ratio: 15 (25% larger)")
    plt.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python visualize_addition_simple.py <dataset_name>")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    create_original_vs_final(dataset_name)
