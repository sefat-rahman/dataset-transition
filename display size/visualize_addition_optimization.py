"""
Visualize the final addition frame and its optimized versions.

Shows:
- Original dataset
- Final addition frame (125% points)
- Topology optimized
- Statistical optimized  
- Density optimized

With scatterplots, persistence diagrams, and error metrics.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
import sys


class AdditionOptimizationVisualizer:
    """Visualize addition optimization comparison."""
    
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
        self.panel_size = 4.0
        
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
            print(f"Warning: Could not compute persistence: {e}")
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
    
    def plot_scatterplot(self, ax, points, title, scatter_size, point_alpha=0.6):
        """Plot scatterplot."""
        scatter_height = scatter_size / self.scatter_aspect_ratio
        point_size = 20 * (scatter_size / self.scatter_size_original) ** 2
        
        ax.scatter(points[:, 0], points[:, 1], s=point_size, alpha=point_alpha, 
                  color='steelblue', edgecolors='navy', linewidths=0.5)
        ax.set_aspect('equal', adjustable='box')
        ax.set_title(title, fontsize=10, fontweight='bold')
        ax.set_xlabel(f'Display: {scatter_size:.1f}" × {scatter_height:.2f}"', fontsize=8)
        ax.grid(True, alpha=0.3)
    
    def plot_persistence(self, ax, dgm, title):
        """Plot persistence diagram."""
        ax.set_aspect('equal', adjustable='box')
        if dgm is not None:
            try:
                plot_diagrams(dgm, ax=ax, legend=False, size=20)
            except:
                ax.text(0.5, 0.5, 'No features', ha='center', va='center',
                       transform=ax.transAxes)
        ax.set_title(title, fontsize=10, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def plot_error_panel(self, ax, datasets_info):
        """Plot error comparison panel."""
        ax.axis('off')
        
        # Title
        title_y = 0.95
        ax.text(0.5, title_y, 'Error Metrics Comparison', 
               ha='center', va='top', fontsize=12, fontweight='bold')
        
        # Table
        y_pos = 0.85
        line_height = 0.08
        
        # Headers
        ax.text(0.15, y_pos, 'Dataset', ha='center', va='top', fontsize=9, fontweight='bold')
        ax.text(0.45, y_pos, 'Points', ha='center', va='top', fontsize=9, fontweight='bold')
        ax.text(0.65, y_pos, 'Stat Err', ha='center', va='top', fontsize=9, fontweight='bold')
        ax.text(0.85, y_pos, 'Topo Err', ha='center', va='top', fontsize=9, fontweight='bold')
        
        # Line under headers
        ax.plot([0.05, 0.95], [y_pos - 0.02, y_pos - 0.02], 'k-', linewidth=1)
        
        y_pos -= 0.05
        
        # Data rows
        for name, info in datasets_info.items():
            y_pos -= line_height
            
            # Color code based on errors
            if info['topo_error'] == 0:
                color = 'green'
            elif info['topo_error'] <= 2:
                color = 'orange'
            else:
                color = 'red'
            
            ax.text(0.15, y_pos, name, ha='center', va='top', fontsize=9)
            ax.text(0.45, y_pos, str(info['n_points']), ha='center', va='top', fontsize=9)
            ax.text(0.65, y_pos, f"{info['stat_error']:.4f}", ha='center', va='top', 
                   fontsize=9, color=color if info['stat_error'] > 1 else 'black')
            ax.text(0.85, y_pos, f"{info['topo_error']:.1f}", ha='center', va='top', 
                   fontsize=9, color=color, fontweight='bold')
        
        # Summary statistics
        y_pos -= line_height * 1.5
        ax.plot([0.05, 0.95], [y_pos + 0.02, y_pos + 0.02], 'k--', linewidth=0.5)
        
        y_pos -= line_height * 0.5
        ax.text(0.5, y_pos, 'Best Results:', ha='center', va='top', 
               fontsize=9, fontweight='bold', style='italic')
        
        # Find best
        best_topo = min(datasets_info.items(), key=lambda x: x[1]['topo_error'])
        best_stat = min(datasets_info.items(), key=lambda x: x[1]['stat_error'])
        
        y_pos -= line_height * 0.8
        ax.text(0.5, y_pos, f"Lowest Topo Error: {best_topo[0]} ({best_topo[1]['topo_error']:.1f})",
               ha='center', va='top', fontsize=8, color='green')
        
        y_pos -= line_height * 0.6
        ax.text(0.5, y_pos, f"Lowest Stat Error: {best_stat[0]} ({best_stat[1]['stat_error']:.4f})",
               ha='center', va='top', fontsize=8, color='green')
    
    def visualize(self):
        """Create comprehensive visualization."""
        # Load all datasets
        original_csv = self.data_dir / f"{self.dataset_name}.csv"
        final_csv = self.addition_dir / "frame_034.csv"  # Assuming 35 frames (0-34)
        topo_csv = self.addition_dir / "final_addition_topo_opt.csv"
        stat_csv = self.addition_dir / "final_addition_stat_opt.csv"
        density_csv = self.addition_dir / "final_addition_density_opt.csv"
        
        # Check files exist
        for csv_file in [original_csv, final_csv, topo_csv, stat_csv, density_csv]:
            if not csv_file.exists():
                print(f"Error: File not found: {csv_file}")
                return
        
        print(f"Loading datasets for {self.dataset_name}...")
        original_points = self.load_data(original_csv)
        final_points = self.load_data(final_csv)
        topo_points = self.load_data(topo_csv)
        stat_points = self.load_data(stat_csv)
        density_points = self.load_data(density_csv)
        
        # Compute reference statistics and persistence
        print("Computing reference statistics and persistence...")
        original_stats = self.compute_statistics(original_points)
        original_pd = self.compute_persistence(original_points)
        
        # Compute for all versions
        print("Computing metrics for all versions...")
        datasets = {
            'Original': (original_points, self.scatter_size_original),
            'Final Addition': (final_points, self.scatter_size_final),
            'Topo Opt': (topo_points, self.scatter_size_final),
            'Stat Opt': (stat_points, self.scatter_size_final),
            'Density Opt': (density_points, self.scatter_size_final)
        }
        
        datasets_info = {}
        datasets_pd = {}
        
        for name, (points, size) in datasets.items():
            stats = self.compute_statistics(points)
            pd_result = self.compute_persistence(points)
            stat_err, topo_err = self.compute_errors(original_stats, stats, original_pd, pd_result)
            
            datasets_info[name] = {
                'n_points': len(points),
                'stat_error': stat_err,
                'topo_error': topo_err
            }
            datasets_pd[name] = pd_result
        
        # Create figure
        print("Creating visualization...")
        fig = plt.figure(figsize=(20, 8))
        
        # Grid: 2 rows × 13 columns
        # Row 1: Original scatter (2 cols), Final (2 cols), Topo (2 cols), Stat (2 cols), Density (2 cols), Error (3 cols)
        # Row 2: Corresponding PDs (all 2 cols each)
        gs = GridSpec(2, 13, figure=fig, hspace=0.3, wspace=0.4,
                     width_ratios=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0.5, 1, 1.5])
        
        # Row 1: Scatterplots
        ax_scatter_orig = fig.add_subplot(gs[0, 0:2])
        ax_scatter_final = fig.add_subplot(gs[0, 2:4])
        ax_scatter_topo = fig.add_subplot(gs[0, 4:6])
        ax_scatter_stat = fig.add_subplot(gs[0, 6:8])
        ax_scatter_density = fig.add_subplot(gs[0, 8:10])
        ax_error = fig.add_subplot(gs[:, 11:13])
        
        # Row 2: Persistence Diagrams
        ax_pd_orig = fig.add_subplot(gs[1, 0:2])
        ax_pd_final = fig.add_subplot(gs[1, 2:4])
        ax_pd_topo = fig.add_subplot(gs[1, 4:6])
        ax_pd_stat = fig.add_subplot(gs[1, 6:8])
        ax_pd_density = fig.add_subplot(gs[1, 8:10])
        
        # Plot scatterplots
        self.plot_scatterplot(ax_scatter_orig, original_points, 
                            f'Original\n({len(original_points)} points)', 
                            self.scatter_size_original)
        self.plot_scatterplot(ax_scatter_final, final_points, 
                            f'Final Addition\n({len(final_points)} points, 125%)', 
                            self.scatter_size_final)
        self.plot_scatterplot(ax_scatter_topo, topo_points, 
                            f'Topology Optimized\n({len(topo_points)} points)', 
                            self.scatter_size_final)
        self.plot_scatterplot(ax_scatter_stat, stat_points, 
                            f'Statistical Optimized\n({len(stat_points)} points)', 
                            self.scatter_size_final)
        self.plot_scatterplot(ax_scatter_density, density_points, 
                            f'Density Optimized\n({len(density_points)} points)', 
                            self.scatter_size_final)
        
        # Plot persistence diagrams
        self.plot_persistence(ax_pd_orig, datasets_pd['Original'], 'Original PD')
        self.plot_persistence(ax_pd_final, datasets_pd['Final Addition'], 'Final Addition PD')
        self.plot_persistence(ax_pd_topo, datasets_pd['Topo Opt'], 'Topo Opt PD')
        self.plot_persistence(ax_pd_stat, datasets_pd['Stat Opt'], 'Stat Opt PD')
        self.plot_persistence(ax_pd_density, datasets_pd['Density Opt'], 'Density Opt PD')
        
        # Plot error panel
        self.plot_error_panel(ax_error, datasets_info)
        
        # Main title
        fig.suptitle(f'Point Addition Optimization Comparison: {self.dataset_name.upper()}\n' +
                    f'Original (100%) → Final Addition (125%) → Optimized Versions',
                    fontsize=14, fontweight='bold')
        
        # Save
        output_path = self.output_dir / f"addition_optimization_comparison.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"\nVisualization saved: {output_path}")
        plt.close()
        
        # Print summary
        print("\n" + "="*70)
        print("  COMPARISON SUMMARY")
        print("="*70)
        for name, info in datasets_info.items():
            print(f"{name:20s}: {info['n_points']:3d} points | " +
                  f"Stat Err: {info['stat_error']:.6f} | Topo Err: {info['topo_error']:.1f}")
        print("="*70)


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python visualize_addition_optimization.py <dataset_name>")
        print("Example: python visualize_addition_optimization.py dino")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    
    visualizer = AdditionOptimizationVisualizer(dataset_name)
    visualizer.visualize()


if __name__ == "__main__":
    main()
