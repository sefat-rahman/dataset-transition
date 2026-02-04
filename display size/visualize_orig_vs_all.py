"""
Create separate comparisons: Original vs each version (Final, Topo, Stat, Density).
All comparisons show original (100%, 8.0") vs larger version (125%, 10.0").
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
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


def compute_errors(orig_stats, curr_stats, orig_pd, curr_pd):
    """Compute errors."""
    stat_err = (
        abs(orig_stats['mean_x'] - curr_stats['mean_x']) +
        abs(orig_stats['mean_y'] - curr_stats['mean_y']) +
        abs(orig_stats['std_x'] - curr_stats['std_x']) +
        abs(orig_stats['std_y'] - curr_stats['std_y']) +
        abs(orig_stats['correlation'] - curr_stats['correlation'])
    )
    
    orig_h1 = len(orig_pd[1]) if orig_pd and len(orig_pd) > 1 else 0
    curr_h1 = len(curr_pd[1]) if curr_pd and len(curr_pd) > 1 else 0
    topo_err = abs(orig_h1 - curr_h1)
    
    return stat_err, topo_err


def create_comparison(dataset_name, original_points, compare_points, 
                      compare_name, output_filename):
    """Create single comparison visualization."""
    
    # Compute metrics
    orig_stats = compute_statistics(original_points)
    comp_stats = compute_statistics(compare_points)
    orig_pd = compute_persistence(original_points)
    comp_pd = compute_persistence(compare_points)
    stat_err, topo_err = compute_errors(orig_stats, comp_stats, orig_pd, comp_pd)
    
    # Create figure
    fig = plt.figure(figsize=(24, 10))
    
    # Absolute positioning: Original (smaller) vs Compare (25% larger)
    # Original: width=0.20, height=0.35
    ax_scatter_orig = fig.add_axes([0.05, 0.52, 0.20, 0.35])
    # Compare: width=0.25, height=0.4375 (25% larger)
    ax_scatter_comp = fig.add_axes([0.32, 0.46, 0.25, 0.4375])
    
    # PDs
    ax_pd_orig = fig.add_axes([0.05, 0.08, 0.20, 0.35])
    ax_pd_comp = fig.add_axes([0.32, 0.08, 0.25, 0.35])
    
    # Stats panel
    ax_stats = fig.add_axes([0.65, 0.08, 0.30, 0.85])
    
    # Plot Original scatterplot
    ax_scatter_orig.scatter(original_points[:, 0], original_points[:, 1], 
                           s=20, alpha=0.7, color='steelblue', 
                           edgecolors='navy', linewidths=0.5)
    ax_scatter_orig.set_title(f'Original\n({len(original_points)} points, 100%)', 
                             fontsize=12, fontweight='bold')
    ax_scatter_orig.set_xlabel('Display: 8.0" × 4.50" (16:9)', fontsize=10, fontweight='bold')
    ax_scatter_orig.grid(True, alpha=0.3)
    
    # Plot Compare scatterplot (25% larger box)
    ax_scatter_comp.scatter(compare_points[:, 0], compare_points[:, 1], 
                            s=20, alpha=0.7, color='steelblue', 
                            edgecolors='navy', linewidths=0.5)
    ax_scatter_comp.set_title(f'{compare_name}\n({len(compare_points)} points, 125%)', 
                              fontsize=12, fontweight='bold')
    ax_scatter_comp.set_xlabel('Display: 10.0" × 5.62" (16:9)', fontsize=10, fontweight='bold')
    ax_scatter_comp.grid(True, alpha=0.3)
    
    # Plot PDs
    ax_pd_orig.set_aspect('equal', adjustable='box')
    if orig_pd:
        plot_diagrams(orig_pd, ax=ax_pd_orig, legend=True, size=30)
    ax_pd_orig.set_title('Original - Persistence', fontsize=11, fontweight='bold')
    ax_pd_orig.grid(True, alpha=0.3)
    
    ax_pd_comp.set_aspect('equal', adjustable='box')
    if comp_pd:
        plot_diagrams(comp_pd, ax=ax_pd_comp, legend=True, size=30)
    ax_pd_comp.set_title(f'{compare_name} - Persistence', fontsize=11, fontweight='bold')
    ax_pd_comp.grid(True, alpha=0.3)
    
    # Stats panel
    ax_stats.axis('off')
    
    y_pos = 0.95
    ax_stats.text(0.5, y_pos, 'Metrics Comparison', ha='center', fontsize=12, fontweight='bold')
    
    y_pos -= 0.08
    ax_stats.text(0.5, y_pos, 'Point Count:', ha='center', fontsize=10, fontweight='bold')
    y_pos -= 0.05
    pct = 100 * len(compare_points) / len(original_points)
    ax_stats.text(0.5, y_pos, f'{len(original_points)} → {len(compare_points)} ({pct:.1f}%)', 
                 ha='center', fontsize=9)
    
    y_pos -= 0.08
    ax_stats.plot([0.1, 0.9], [y_pos, y_pos], 'k-', linewidth=1)
    
    y_pos -= 0.06
    ax_stats.text(0.5, y_pos, 'Statistical Metrics:', ha='center', fontsize=10, fontweight='bold')
    
    y_pos -= 0.06
    metrics = [
        ('Mean X', orig_stats['mean_x'], comp_stats['mean_x']),
        ('Mean Y', orig_stats['mean_y'], comp_stats['mean_y']),
        ('Std X', orig_stats['std_x'], comp_stats['std_x']),
        ('Std Y', orig_stats['std_y'], comp_stats['std_y']),
        ('Correlation', orig_stats['correlation'], comp_stats['correlation'])
    ]
    
    for name, orig, comp in metrics:
        diff = abs(orig - comp)
        color = 'green' if diff < 0.1 else ('orange' if diff < 0.5 else 'red')
        ax_stats.text(0.05, y_pos, name, ha='left', fontsize=8)
        ax_stats.text(0.50, y_pos, f'{orig:.3f}', ha='center', fontsize=8)
        ax_stats.text(0.68, y_pos, '→', ha='center', fontsize=8)
        ax_stats.text(0.95, y_pos, f'{comp:.3f}', ha='right', fontsize=8, color=color)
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
    fig.suptitle(f'{dataset_name.upper()}: Original vs {compare_name}', 
                fontsize=14, fontweight='bold', y=0.98)
    
    # Save
    return output_filename, stat_err, topo_err


def create_all_comparisons(dataset_name):
    """Create all four separate comparisons."""
    
    data_dir = Path("data")
    addition_dir = Path("Result") / "POINT_ADDITION" / dataset_name
    
    # Load original
    original_csv = data_dir / f"{dataset_name}.csv"
    original_points = load_data(original_csv)
    
    # Load all versions
    final_csv = addition_dir / "frame_034.csv"
    topo_csv = addition_dir / "final_addition_topo_opt.csv"
    stat_csv = addition_dir / "final_addition_stat_opt.csv"
    density_csv = addition_dir / "final_addition_density_opt.csv"
    
    final_points = load_data(final_csv)
    topo_points = load_data(topo_csv)
    stat_points = load_data(stat_csv)
    density_points = load_data(density_csv)
    
    print(f"\nCreating separate comparisons for {dataset_name}...")
    print("="*70)
    
    # Create 4 separate comparisons
    comparisons = [
        (final_points, "Final Addition (No Opt)", "comp_orig_vs_final.png"),
        (topo_points, "Topology Optimized", "comp_orig_vs_topo.png"),
        (stat_points, "Statistical Optimized", "comp_orig_vs_stat.png"),
        (density_points, "Density Optimized", "comp_orig_vs_density.png")
    ]
    
    for points, name, filename in comparisons:
        output_path = addition_dir / filename
        create_comparison(dataset_name, original_points, points, name, filename)
        
        # Save the figure
        plt.savefig(output_path, dpi=150, bbox_inches='tight', pad_inches=0.3)
        print(f"[OK] Saved: {filename}")
        plt.close()
    
    print("="*70)
    print(f"All comparisons saved to: {addition_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python visualize_orig_vs_all.py <dataset_name>")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    create_all_comparisons(dataset_name)
