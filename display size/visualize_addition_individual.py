"""
Create individual comparison visualizations for point addition.

Shows detailed comparisons:
1. Original vs Final Addition (no optimization) - to see display size growth
2. Final Addition vs Topology Optimized
3. Final Addition vs Statistical Optimized
4. Final Addition vs Density Optimized

Each comparison uses larger plots to make density changes visible.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
import sys


class IndividualComparisonVisualizer:
    """Create individual comparison visualizations."""
    
    def __init__(self, dataset_name, data_dir="data", base_output_dir="Result"):
        """Initialize visualizer."""
        self.dataset_name = dataset_name
        self.data_dir = Path(data_dir)
        self.addition_dir = Path(base_output_dir) / "POINT_ADDITION" / dataset_name
        self.output_dir = self.addition_dir
        
        # Display sizes
        self.scatter_aspect_ratio = 16.0 / 9.0
        self.scatter_size_original = 8.0  # Original size
        self.scatter_size_final = 10.0    # 125% size
        
    def load_data(self, csv_path):
        """Load point data from CSV."""
        df = pd.read_csv(csv_path)
        return df[['x', 'y']].values
    
    def compute_statistics(self, points):
        """Compute statistical metrics."""
        return {
            'mean_x': np.mean(points[:, 0]),
            'mean_y': np.mean(points[:, 1]),
            'std_x': np.std(points[:, 0]),
            'std_y': np.std(points[:, 1]),
            'correlation': np.corrcoef(points[:, 0], points[:, 1])[0, 1]
        }
    
    def compute_persistence(self, points):
        """Compute persistence diagram."""
        try:
            result = ripser(points, maxdim=1)
            return result['dgms']
        except Exception as e:
            return None
    
    def compute_errors(self, original_stats, current_stats, original_pd, current_pd):
        """Compute error metrics."""
        # Statistical error
        stat_error = (
            abs(original_stats['mean_x'] - current_stats['mean_x']) +
            abs(original_stats['mean_y'] - current_stats['mean_y']) +
            abs(original_stats['std_x'] - current_stats['std_x']) +
            abs(original_stats['std_y'] - current_stats['std_y']) +
            abs(original_stats['correlation'] - current_stats['correlation'])
        )
        
        # Topological error
        topo_error = 0.0
        if original_pd is not None and current_pd is not None:
            orig_h1 = len(original_pd[1]) if len(original_pd) > 1 else 0
            curr_h1 = len(current_pd[1]) if len(current_pd) > 1 else 0
            topo_error = abs(orig_h1 - curr_h1)
        
        return stat_error, topo_error
    
    def plot_scatterplot(self, ax, points, title, scatter_size, point_alpha=0.7):
        """Plot scatterplot with size information."""
        scatter_height = scatter_size / self.scatter_aspect_ratio
        point_size = 20 * (scatter_size / self.scatter_size_original) ** 2
        
        ax.scatter(points[:, 0], points[:, 1], s=point_size, alpha=point_alpha, 
                  color='steelblue', edgecolors='navy', linewidths=0.5)
        ax.set_aspect('equal', adjustable='box')
        ax.set_title(title, fontsize=12, fontweight='bold', pad=10)
        ax.set_xlabel(f'Display Size: {scatter_size:.1f}" × {scatter_height:.2f}" (16:9)', 
                     fontsize=10, fontweight='bold')
        ax.set_ylabel(f'{len(points)} points', fontsize=10, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--')
    
    def plot_persistence(self, ax, dgm, title, n_points):
        """Plot persistence diagram."""
        ax.set_aspect('equal', adjustable='box')
        if dgm is not None:
            try:
                plot_diagrams(dgm, ax=ax, legend=True, size=30)
                # Count features
                h0_count = len(dgm[0]) if len(dgm) > 0 else 0
                h1_count = len(dgm[1]) if len(dgm) > 1 else 0
                feature_text = f'H0: {h0_count}, H1: {h1_count}'
                ax.text(0.02, 0.98, feature_text, transform=ax.transAxes,
                       fontsize=9, va='top', bbox=dict(boxstyle='round', 
                       facecolor='wheat', alpha=0.7))
            except:
                ax.text(0.5, 0.5, 'No features', ha='center', va='center',
                       transform=ax.transAxes, fontsize=10)
        ax.set_title(title, fontsize=12, fontweight='bold', pad=10)
        ax.grid(True, alpha=0.3, linestyle='--')
    
    def plot_stats_panel(self, ax, original_stats, current_stats, original_pd, current_pd, 
                        comparison_name, n_original, n_current):
        """Plot statistics comparison panel."""
        ax.axis('off')
        
        # Title
        ax.text(0.5, 0.97, 'Metrics Comparison', 
               ha='center', va='top', fontsize=11, fontweight='bold')
        ax.text(0.5, 0.92, comparison_name, 
               ha='center', va='top', fontsize=9, style='italic')
        
        y_pos = 0.85
        line_height = 0.055
        
        # Point count comparison
        ax.text(0.5, y_pos, 'Point Count:', ha='center', va='top', 
               fontsize=9, fontweight='bold')
        y_pos -= line_height
        ax.text(0.5, y_pos, f'{n_original} → {n_current} ({100*n_current/n_original:.1f}%)', 
               ha='center', va='top', fontsize=8)
        
        y_pos -= line_height * 1.3
        ax.plot([0.1, 0.9], [y_pos, y_pos], 'k-', linewidth=0.8)
        
        # Statistical metrics
        y_pos -= line_height * 1.1
        ax.text(0.5, y_pos, 'Statistical Metrics:', ha='center', va='top', 
               fontsize=9, fontweight='bold')
        
        y_pos -= line_height * 1.1
        metrics = [
            ('Mean X', original_stats['mean_x'], current_stats['mean_x']),
            ('Mean Y', original_stats['mean_y'], current_stats['mean_y']),
            ('Std X', original_stats['std_x'], current_stats['std_x']),
            ('Std Y', original_stats['std_y'], current_stats['std_y']),
            ('Correlation', original_stats['correlation'], current_stats['correlation'])
        ]
        
        for metric_name, orig_val, curr_val in metrics:
            diff = abs(orig_val - curr_val)
            color = 'green' if diff < 0.1 else ('orange' if diff < 0.5 else 'red')
            
            ax.text(0.05, y_pos, metric_name, ha='left', va='top', fontsize=7.5)
            ax.text(0.50, y_pos, f'{orig_val:.3f}', ha='center', va='top', fontsize=7.5)
            ax.text(0.70, y_pos, '→', ha='center', va='top', fontsize=7.5)
            ax.text(0.95, y_pos, f'{curr_val:.3f}', ha='right', va='top', 
                   fontsize=7.5, color=color)
            y_pos -= line_height * 0.9
        
        # Compute overall errors
        stat_err, topo_err = self.compute_errors(original_stats, current_stats, 
                                                 original_pd, current_pd)
        
        y_pos -= line_height * 0.5
        ax.plot([0.1, 0.9], [y_pos, y_pos], 'k-', linewidth=0.8)
        
        # Error summary
        y_pos -= line_height * 1.1
        ax.text(0.5, y_pos, 'Overall Errors:', ha='center', va='top', 
               fontsize=9, fontweight='bold')
        
        y_pos -= line_height * 1.1
        stat_color = 'green' if stat_err < 0.5 else ('orange' if stat_err < 1.5 else 'red')
        topo_color = 'green' if topo_err == 0 else ('orange' if topo_err <= 2 else 'red')
        
        ax.text(0.3, y_pos, 'Statistical:', ha='right', va='top', fontsize=8)
        ax.text(0.75, y_pos, f'{stat_err:.4f}', ha='right', va='top', 
               fontsize=8, color=stat_color, fontweight='bold')
        
        y_pos -= line_height
        ax.text(0.3, y_pos, 'Topological:', ha='right', va='top', fontsize=8)
        ax.text(0.75, y_pos, f'{topo_err:.1f}', ha='right', va='top', 
               fontsize=8, color=topo_color, fontweight='bold')
        
        # Display size info
        y_pos -= line_height * 1.3
        ax.plot([0.1, 0.9], [y_pos, y_pos], 'k--', linewidth=0.5)
        
        y_pos -= line_height * 1.1
        ax.text(0.5, y_pos, 'Display Size Growth:', ha='center', va='top', 
               fontsize=9, fontweight='bold')
        
        y_pos -= line_height
        height_orig = self.scatter_size_original / self.scatter_aspect_ratio
        height_final = self.scatter_size_final / self.scatter_aspect_ratio
        ax.text(0.5, y_pos, 
               f'{self.scatter_size_original:.1f}" × {height_orig:.2f}"',
               ha='center', va='top', fontsize=7.5)
        
        y_pos -= line_height * 0.85
        ax.text(0.5, y_pos, '↓', ha='center', va='top', fontsize=9)
        
        y_pos -= line_height * 0.85
        ax.text(0.5, y_pos, 
               f'{self.scatter_size_final:.1f}" × {height_final:.2f}"',
               ha='center', va='top', fontsize=7.5)
        
        y_pos -= line_height * 0.9
        size_increase = ((self.scatter_size_final / self.scatter_size_original) - 1) * 100
        ax.text(0.5, y_pos, f'(+{size_increase:.0f}% area)', 
               ha='center', va='top', fontsize=7, style='italic', color='blue')
    
    def create_comparison(self, points1, points2, pd1, pd2, stats1, stats2,
                         title1, title2, size1, size2, comparison_name, output_name):
        """Create a single comparison visualization."""
        fig = plt.figure(figsize=(20, 7))
        
        # Simple approach: Use width_ratios to make second plot 25% larger if sizes differ
        # size1 = 8.0", size2 = 10.0" means size2 is 1.25x larger
        if abs(size1 - size2) > 0.01:
            # Original vs Final: 8 vs 10 = 4 vs 5 ratio
            width1 = 4
            width2 = 5  # 25% larger
        else:
            # Both same size
            width1 = 4
            width2 = 4
        
        # Grid: [scatter1][gap][scatter2][gap][stats panel]
        gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.5,
                     width_ratios=[width1, width2, 3])
        
        # Scatterplots
        ax_scatter1 = fig.add_subplot(gs[0, 0])
        ax_scatter2 = fig.add_subplot(gs[0, 1])
        
        # Persistence diagrams
        ax_pd1 = fig.add_subplot(gs[1, 0])
        ax_pd2 = fig.add_subplot(gs[1, 1])
        
        # Stats panel (spans both rows)
        ax_stats = fig.add_subplot(gs[:, 2])
        
        # Plot scatterplots
        self.plot_scatterplot(ax_scatter1, points1, title1, size1)
        self.plot_scatterplot(ax_scatter2, points2, title2, size2)
        
        # Plot persistence diagrams
        self.plot_persistence(ax_pd1, pd1, f'{title1} - Persistence', len(points1))
        self.plot_persistence(ax_pd2, pd2, f'{title2} - Persistence', len(points2))
        
        # Plot stats panel
        original_stats = stats1
        current_stats = stats2
        original_pd = pd1
        current_pd = pd2
        
        self.plot_stats_panel(ax_stats, original_stats, current_stats, 
                            original_pd, current_pd, comparison_name,
                            len(points1), len(points2))
        
        # Main title with more top padding
        fig.suptitle(f'{self.dataset_name.upper()}: {comparison_name}', 
                    fontsize=14, fontweight='bold', y=0.98)
        
        # Save
        output_path = self.output_dir / output_name
        plt.savefig(output_path, dpi=150, bbox_inches='tight', pad_inches=0.3)
        print(f"Saved: {output_path}")
        plt.close()
    
    def create_all_comparisons(self):
        """Create all individual comparison visualizations."""
        # Load all datasets
        original_csv = self.data_dir / f"{self.dataset_name}.csv"
        final_csv = self.addition_dir / "frame_034.csv"
        topo_csv = self.addition_dir / "final_addition_topo_opt.csv"
        stat_csv = self.addition_dir / "final_addition_stat_opt.csv"
        density_csv = self.addition_dir / "final_addition_density_opt.csv"
        
        # Check files exist
        required_files = [original_csv, final_csv, topo_csv, stat_csv, density_csv]
        for csv_file in required_files:
            if not csv_file.exists():
                print(f"Error: File not found: {csv_file}")
                return
        
        print(f"\nCreating individual comparison visualizations for {self.dataset_name}...")
        print("="*70)
        
        # Load data
        original_points = self.load_data(original_csv)
        final_points = self.load_data(final_csv)
        topo_points = self.load_data(topo_csv)
        stat_points = self.load_data(stat_csv)
        density_points = self.load_data(density_csv)
        
        # Compute statistics and persistence
        original_stats = self.compute_statistics(original_points)
        final_stats = self.compute_statistics(final_points)
        topo_stats = self.compute_statistics(topo_points)
        stat_stats = self.compute_statistics(stat_points)
        density_stats = self.compute_statistics(density_points)
        
        original_pd = self.compute_persistence(original_points)
        final_pd = self.compute_persistence(final_points)
        topo_pd = self.compute_persistence(topo_points)
        stat_pd = self.compute_persistence(stat_points)
        density_pd = self.compute_persistence(density_points)
        
        # 1. Original vs Final Addition (no optimization)
        print("\n1. Creating: Original vs Final Addition (No Optimization)")
        self.create_comparison(
            original_points, final_points,
            original_pd, final_pd,
            original_stats, final_stats,
            "Original\n(100%)", "Final Addition\n(125% - No Optimization)",
            self.scatter_size_original, self.scatter_size_final,
            "Original vs Final Addition (No Optimization)",
            "comparison_01_original_vs_final.png"
        )
        
        # 2. Final Addition vs Topology Optimized
        print("2. Creating: Final Addition vs Topology Optimized")
        self.create_comparison(
            final_points, topo_points,
            final_pd, topo_pd,
            final_stats, topo_stats,
            "Final Addition\n(No Optimization)", "Topology Optimized\n(Minimal Perturbation)",
            self.scatter_size_final, self.scatter_size_final,
            "Final Addition vs Topology Optimized",
            "comparison_02_final_vs_topo.png"
        )
        
        # 3. Final Addition vs Statistical Optimized
        print("3. Creating: Final Addition vs Statistical Optimized")
        self.create_comparison(
            final_points, stat_points,
            final_pd, stat_pd,
            final_stats, stat_stats,
            "Final Addition\n(No Optimization)", "Statistical Optimized\n(Minimal Perturbation)",
            self.scatter_size_final, self.scatter_size_final,
            "Final Addition vs Statistical Optimized",
            "comparison_03_final_vs_stat.png"
        )
        
        # 4. Final Addition vs Density Optimized
        print("4. Creating: Final Addition vs Density Optimized")
        self.create_comparison(
            final_points, density_points,
            final_pd, density_pd,
            final_stats, density_stats,
            "Final Addition\n(No Optimization)", "Density Optimized\n(Minimal Perturbation)",
            self.scatter_size_final, self.scatter_size_final,
            "Final Addition vs Density Optimized",
            "comparison_04_final_vs_density.png"
        )
        
        print("\n" + "="*70)
        print("All individual comparisons created successfully!")
        print(f"Output directory: {self.output_dir}")
        print("="*70)


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python visualize_addition_individual.py <dataset_name>")
        print("Example: python visualize_addition_individual.py dino")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    
    visualizer = IndividualComparisonVisualizer(dataset_name)
    visualizer.create_all_comparisons()


if __name__ == "__main__":
    main()
