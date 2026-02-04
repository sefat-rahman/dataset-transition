"""
Visualization comparing original frame with all three optimization strategies.

Creates a comprehensive comparison showing:
- Original scatterplot + PD
- Topology-optimized scatterplot + PD
- Statistical-optimized scatterplot + PD  
- Density-optimized scatterplot + PD
- Error metrics comparison

Each scatterplot uses appropriate size (original: 100%, optimized: 50%)
All PDs use the same consistent size for comparison
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
import sys


class OptimizationComparisonVisualizer:
    """Creates comparison visualization of optimization strategies."""
    
    def __init__(self, dataset_name, base_output_dir="Result"):
        """
        Initialize visualizer.
        
        Args:
            dataset_name: Name of dataset (e.g., 'dino')
            base_output_dir: Base directory containing FPS_ONLY results
        """
        self.dataset_name = dataset_name
        self.base_output_dir = Path(base_output_dir)
        self.fps_dir = self.base_output_dir / "FPS_ONLY" / dataset_name
        
        # Display size parameters
        self.scatter_initial_size = 8.0  # inches
        self.scatter_final_ratio = 0.5   # 50% of original
        self.scatter_final_size = self.scatter_initial_size * self.scatter_final_ratio
        self.scatter_aspect_ratio = 16.0 / 9.0
        
        # Calculate heights
        self.scatter_initial_height = self.scatter_initial_size / self.scatter_aspect_ratio
        self.scatter_final_height = self.scatter_final_size / self.scatter_aspect_ratio
        
        # PD size (consistent for all)
        self.pd_size = 3.0  # inches (same for original and optimized)
        
        # Panel size for error metrics
        self.panel_size = 4.0
        
    def load_data(self, csv_path):
        """Load point data from CSV file."""
        df = pd.read_csv(csv_path)
        return df[['x', 'y']].values
    
    def compute_persistence(self, points):
        """Compute persistence diagram."""
        try:
            result = ripser(points, maxdim=1)
            return result['dgms']
        except Exception as e:
            print(f"Warning: Could not compute persistence: {e}")
            return None
    
    def compute_statistics(self, points):
        """Compute statistical metrics."""
        return {
            'mean_x': np.mean(points[:, 0]),
            'mean_y': np.mean(points[:, 1]),
            'std_x': np.std(points[:, 0]),
            'std_y': np.std(points[:, 1]),
            'correlation': np.corrcoef(points[:, 0], points[:, 1])[0, 1]
        }
    
    def compute_errors(self, original_points, optimized_points):
        """Compute error metrics between original and optimized."""
        orig_stats = self.compute_statistics(original_points)
        opt_stats = self.compute_statistics(optimized_points)
        
        # Statistical error
        stat_error = (
            abs(orig_stats['mean_x'] - opt_stats['mean_x']) +
            abs(orig_stats['mean_y'] - opt_stats['mean_y']) +
            abs(orig_stats['std_x'] - opt_stats['std_x']) +
            abs(orig_stats['std_y'] - opt_stats['std_y']) +
            abs(orig_stats['correlation'] - opt_stats['correlation'])
        )
        
        # Topological error (if persistence can be computed)
        topo_error = 0.0
        orig_pd = self.compute_persistence(original_points)
        opt_pd = self.compute_persistence(optimized_points)
        
        if orig_pd is not None and opt_pd is not None:
            # Simple topological error based on number of features
            orig_h1_count = len(orig_pd[1]) if len(orig_pd) > 1 else 0
            opt_h1_count = len(opt_pd[1]) if len(opt_pd) > 1 else 0
            topo_error = abs(orig_h1_count - opt_h1_count)
        
        return {
            'statistical': stat_error,
            'topological': topo_error,
            'delta_mean_x': opt_stats['mean_x'] - orig_stats['mean_x'],
            'delta_mean_y': opt_stats['mean_y'] - orig_stats['mean_y'],
            'delta_std_x': opt_stats['std_x'] - orig_stats['std_x'],
            'delta_std_y': opt_stats['std_y'] - orig_stats['std_y'],
            'delta_corr': opt_stats['correlation'] - orig_stats['correlation']
        }
    
    def create_comparison_visualization(self, output_path=None):
        """
        Create comprehensive comparison visualization.
        
        Layout (2 rows × 6 columns):
        Row 1: Original Scatter | FPS Only Scatter | Topo Scatter | Stat Scatter | Density Scatter | Error Panel
        Row 2: Original PD      | FPS Only PD      | Topo PD      | Stat PD      | Density PD      | (continues)
        
        Error panel spans both rows in the last column.
        """
        # Load all data
        original_csv = self.fps_dir / "frame_000.csv"
        fps_final_csv = self.fps_dir / "final_fps_only.csv"
        topo_csv = self.fps_dir / "final_topo_opt.csv"
        stat_csv = self.fps_dir / "final_stat_opt.csv"
        density_csv = self.fps_dir / "final_density_opt.csv"
        
        if not original_csv.exists():
            print(f"Error: Original frame not found: {original_csv}")
            return
        
        original_points = self.load_data(original_csv)
        
        # Load FPS final and optimized versions (if they exist)
        fps_points = self.load_data(fps_final_csv) if fps_final_csv.exists() else None
        topo_points = self.load_data(topo_csv) if topo_csv.exists() else None
        stat_points = self.load_data(stat_csv) if stat_csv.exists() else None
        density_points = self.load_data(density_csv) if density_csv.exists() else None
        
        # Compute persistence diagrams
        original_pd = self.compute_persistence(original_points)
        fps_pd = self.compute_persistence(fps_points) if fps_points is not None else None
        topo_pd = self.compute_persistence(topo_points) if topo_points is not None else None
        stat_pd = self.compute_persistence(stat_points) if stat_points is not None else None
        density_pd = self.compute_persistence(density_points) if density_points is not None else None
        
        # Compute PD axis limits from original
        if original_pd is not None and len(original_pd) > 1:
            h1_features = original_pd[1]
            if len(h1_features) > 0:
                finite_h1 = h1_features[np.isfinite(h1_features).all(axis=1)]
                if len(finite_h1) > 0:
                    pd_xlim = np.max(finite_h1[:, 0]) * 1.1
                    pd_ylim = np.max(finite_h1[:, 1]) * 1.1
                else:
                    pd_xlim, pd_ylim = 100, 100
            else:
                pd_xlim, pd_ylim = 100, 100
        else:
            pd_xlim, pd_ylim = 100, 100
        
        # Add 5% padding
        padding = pd_xlim * 0.05
        
        # Create figure with new grid layout
        # Layout: 2 rows × 13 columns
        # Row 1: Original scatter (2 cols), FPS (1 col), Topo (1 col), Stat (1 col), Density (1 col) + spacing
        # Row 2: Original PD (2 cols), FPS PD (2 cols), Topo PD (2 cols), Stat PD (2 cols), Density PD (2 cols), Error (1 col)
        
        fig = plt.figure(figsize=(32, 9))
        
        # Row 1: Original gets 2, others get 1 each, plus spacing and error
        # Row 2: All PDs get 2 each for equal size
        gs = GridSpec(2, 13, figure=fig, hspace=0.35, wspace=0.4,
                     width_ratios=[1, 1, 1, 1, 1, 1, 0.5, 1, 1, 1, 1, 1, 1.5],  
                     # Cols: 0-1=Orig(2), 2=FPS, 3=Topo, 4=Stat, 5=Density, 6=space, 7-8=Orig PD(2), 9-10=FPS PD(2), 11-12=Error
                     height_ratios=[1.2, 1])  # Top row slightly taller for scatterplots
        
        # Point sizes
        original_point_size = 20  # Full size
        optimized_point_size = 20 * (self.scatter_final_ratio ** 2)  # Scaled down
        
        # ====== ROW 1: SCATTERPLOTS ======
        
        # Original Scatterplot (spans 2 columns)
        ax_orig_scatter = fig.add_subplot(gs[0, 0:2])
        ax_orig_scatter.scatter(original_points[:, 0], original_points[:, 1], 
                               s=original_point_size, alpha=0.7, color='#1f77b4')
        ax_orig_scatter.set_aspect('equal')
        ax_orig_scatter.set_title(f'Original\n{len(original_points)} pts, {self.scatter_initial_size:.1f}"×{self.scatter_initial_height:.2f}"', 
                                 fontsize=10, fontweight='bold')
        ax_orig_scatter.set_xlabel('X', fontsize=9)
        ax_orig_scatter.set_ylabel('Y', fontsize=9)
        ax_orig_scatter.tick_params(labelsize=8)
        ax_orig_scatter.grid(True, alpha=0.3)
        
        # FPS Only Scatterplot (1 column)
        if fps_points is not None:
            ax_fps_scatter = fig.add_subplot(gs[0, 2])
            ax_fps_scatter.scatter(fps_points[:, 0], fps_points[:, 1], 
                                   s=optimized_point_size, alpha=0.7, color='#9467bd')
            ax_fps_scatter.set_aspect('equal')
            ax_fps_scatter.set_title(f'FPS Only\n{len(fps_points)} pts, {self.scatter_final_size:.1f}"×{self.scatter_final_height:.2f}"', 
                                     fontsize=9, fontweight='bold')
            ax_fps_scatter.set_xlabel('X', fontsize=8)
            ax_fps_scatter.set_ylabel('Y', fontsize=8)
            ax_fps_scatter.tick_params(labelsize=7)
            ax_fps_scatter.grid(True, alpha=0.3)
        
        # Topology Optimized Scatterplot (1 column)
        if topo_points is not None:
            ax_topo_scatter = fig.add_subplot(gs[0, 3])
            ax_topo_scatter.scatter(topo_points[:, 0], topo_points[:, 1], 
                                   s=optimized_point_size, alpha=0.7, color='#2ca02c')
            ax_topo_scatter.set_aspect('equal')
            ax_topo_scatter.set_title(f'Topo Opt.\n{len(topo_points)} pts, {self.scatter_final_size:.1f}"×{self.scatter_final_height:.2f}"', 
                                     fontsize=9, fontweight='bold')
            ax_topo_scatter.set_xlabel('X', fontsize=8)
            ax_topo_scatter.set_ylabel('Y', fontsize=8)
            ax_topo_scatter.tick_params(labelsize=7)
            ax_topo_scatter.grid(True, alpha=0.3)
        
        # Statistical Optimized Scatterplot (1 column)
        if stat_points is not None:
            ax_stat_scatter = fig.add_subplot(gs[0, 4])
            ax_stat_scatter.scatter(stat_points[:, 0], stat_points[:, 1], 
                                   s=optimized_point_size, alpha=0.7, color='#ff7f0e')
            ax_stat_scatter.set_aspect('equal')
            ax_stat_scatter.set_title(f'Stat Opt.\n{len(stat_points)} pts, {self.scatter_final_size:.1f}"×{self.scatter_final_height:.2f}"', 
                                     fontsize=9, fontweight='bold')
            ax_stat_scatter.set_xlabel('X', fontsize=8)
            ax_stat_scatter.set_ylabel('Y', fontsize=8)
            ax_stat_scatter.tick_params(labelsize=7)
            ax_stat_scatter.grid(True, alpha=0.3)
        
        # Density Optimized Scatterplot (1 column)
        if density_points is not None:
            ax_density_scatter = fig.add_subplot(gs[0, 5])
            ax_density_scatter.scatter(density_points[:, 0], density_points[:, 1], 
                                      s=optimized_point_size, alpha=0.7, color='#d62728')
            ax_density_scatter.set_aspect('equal')
            ax_density_scatter.set_title(f'Density Opt.\n{len(density_points)} pts, {self.scatter_final_size:.1f}"×{self.scatter_final_height:.2f}"', 
                                        fontsize=9, fontweight='bold')
            ax_density_scatter.set_xlabel('X', fontsize=8)
            ax_density_scatter.set_ylabel('Y', fontsize=8)
            ax_density_scatter.tick_params(labelsize=7)
            ax_density_scatter.grid(True, alpha=0.3)
        
        # ====== ROW 2: PERSISTENCE DIAGRAMS (all same size) ======
        
        # Original PD (spans 2 columns to center below original scatterplot)
        ax_orig_pd = fig.add_subplot(gs[1, 0:2])
        if original_pd is not None:
            plot_diagrams(original_pd, ax=ax_orig_pd, legend=False)
            ax_orig_pd.set_xlim([-padding, pd_xlim + padding])
            ax_orig_pd.set_ylim([-padding, pd_ylim + padding])
        ax_orig_pd.set_title('Original PD', fontsize=9, fontweight='bold')
        ax_orig_pd.set_aspect('equal')
        ax_orig_pd.tick_params(labelsize=8)
        ax_orig_pd.grid(True, alpha=0.3)
        
        # FPS Only PD
        if fps_points is not None:
            ax_fps_pd = fig.add_subplot(gs[1, 2:4])
            if fps_pd is not None:
                plot_diagrams(fps_pd, ax=ax_fps_pd, legend=False)
                ax_fps_pd.set_xlim([-padding, pd_xlim + padding])
                ax_fps_pd.set_ylim([-padding, pd_ylim + padding])
            ax_fps_pd.set_title('FPS PD', fontsize=9, fontweight='bold')
            ax_fps_pd.set_aspect('equal')
            ax_fps_pd.tick_params(labelsize=8)
            ax_fps_pd.grid(True, alpha=0.3)
        
        # Topology PD
        if topo_points is not None:
            ax_topo_pd = fig.add_subplot(gs[1, 4:6])
            if topo_pd is not None:
                plot_diagrams(topo_pd, ax=ax_topo_pd, legend=False)
                ax_topo_pd.set_xlim([-padding, pd_xlim + padding])
                ax_topo_pd.set_ylim([-padding, pd_ylim + padding])
            ax_topo_pd.set_title('Topo PD', fontsize=9, fontweight='bold')
            ax_topo_pd.set_aspect('equal')
            ax_topo_pd.tick_params(labelsize=8)
            ax_topo_pd.grid(True, alpha=0.3)
        
        # Statistical PD
        if stat_points is not None:
            ax_stat_pd = fig.add_subplot(gs[1, 7:9])
            if stat_pd is not None:
                plot_diagrams(stat_pd, ax=ax_stat_pd, legend=False)
                ax_stat_pd.set_xlim([-padding, pd_xlim + padding])
                ax_stat_pd.set_ylim([-padding, pd_ylim + padding])
            ax_stat_pd.set_title('Stat PD', fontsize=9, fontweight='bold')
            ax_stat_pd.set_aspect('equal')
            ax_stat_pd.tick_params(labelsize=8)
            ax_stat_pd.grid(True, alpha=0.3)
        
        # Density PD
        if density_points is not None:
            ax_density_pd = fig.add_subplot(gs[1, 9:11])
            if density_pd is not None:
                plot_diagrams(density_pd, ax=ax_density_pd, legend=False)
                ax_density_pd.set_xlim([-padding, pd_xlim + padding])
                ax_density_pd.set_ylim([-padding, pd_ylim + padding])
            ax_density_pd.set_title('Density PD', fontsize=9, fontweight='bold')
            ax_density_pd.set_aspect('equal')
            ax_density_pd.tick_params(labelsize=8)
            ax_density_pd.grid(True, alpha=0.3)
        
        # ====== ERROR METRICS PANEL (spans both rows, columns 7-8) ======
        
        ax_errors = fig.add_subplot(gs[:, 11:13])
        ax_errors.set_xlim(0, 1)
        ax_errors.set_ylim(0, 1)
        ax_errors.axis('off')
        
        # Compute errors for all strategies
        errors_text = f"═══ ERROR METRICS ═══\n"
        errors_text += f"(vs Original)\n\n"
        
        if fps_points is not None:
            fps_errors = self.compute_errors(original_points, fps_points)
            errors_text += f"FPS ONLY:\n"
            errors_text += f"  Stat Err: {fps_errors['statistical']:.6f}\n"
            errors_text += f"  Topo Err: {fps_errors['topological']:.1f}\n"
            errors_text += f"  Δ Mean X: {fps_errors['delta_mean_x']:+.4f}\n"
            errors_text += f"  Δ Mean Y: {fps_errors['delta_mean_y']:+.4f}\n"
            errors_text += f"  Δ Std X: {fps_errors['delta_std_x']:+.4f}\n"
            errors_text += f"  Δ Std Y: {fps_errors['delta_std_y']:+.4f}\n"
            errors_text += f"  Δ Corr: {fps_errors['delta_corr']:+.6f}\n\n"
        
        if topo_points is not None:
            topo_errors = self.compute_errors(original_points, topo_points)
            errors_text += f"TOPOLOGY OPT:\n"
            errors_text += f"  Stat Err: {topo_errors['statistical']:.6f}\n"
            errors_text += f"  Topo Err: {topo_errors['topological']:.1f}\n"
            errors_text += f"  Δ Mean X: {topo_errors['delta_mean_x']:+.4f}\n"
            errors_text += f"  Δ Mean Y: {topo_errors['delta_mean_y']:+.4f}\n"
            errors_text += f"  Δ Std X: {topo_errors['delta_std_x']:+.4f}\n"
            errors_text += f"  Δ Std Y: {topo_errors['delta_std_y']:+.4f}\n"
            errors_text += f"  Δ Corr: {topo_errors['delta_corr']:+.6f}\n\n"
        
        if stat_points is not None:
            stat_errors = self.compute_errors(original_points, stat_points)
            errors_text += f"STATISTICAL OPT:\n"
            errors_text += f"  Stat Err: {stat_errors['statistical']:.6f}\n"
            errors_text += f"  Topo Err: {stat_errors['topological']:.1f}\n"
            errors_text += f"  Δ Mean X: {stat_errors['delta_mean_x']:+.4f}\n"
            errors_text += f"  Δ Mean Y: {stat_errors['delta_mean_y']:+.4f}\n"
            errors_text += f"  Δ Std X: {stat_errors['delta_std_x']:+.4f}\n"
            errors_text += f"  Δ Std Y: {stat_errors['delta_std_y']:+.4f}\n"
            errors_text += f"  Δ Corr: {stat_errors['delta_corr']:+.6f}\n\n"
        
        if density_points is not None:
            density_errors = self.compute_errors(original_points, density_points)
            errors_text += f"DENSITY OPT:\n"
            errors_text += f"  Stat Err: {density_errors['statistical']:.6f}\n"
            errors_text += f"  Topo Err: {density_errors['topological']:.1f}\n"
            errors_text += f"  Δ Mean X: {density_errors['delta_mean_x']:+.4f}\n"
            errors_text += f"  Δ Mean Y: {density_errors['delta_mean_y']:+.4f}\n"
            errors_text += f"  Δ Std X: {density_errors['delta_std_x']:+.4f}\n"
            errors_text += f"  Δ Std Y: {density_errors['delta_std_y']:+.4f}\n"
            errors_text += f"  Δ Corr: {density_errors['delta_corr']:+.6f}"
        
        ax_errors.text(0.05, 0.98, errors_text, fontsize=7.5, family='monospace',
                      verticalalignment='top', transform=ax_errors.transAxes,
                      bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.5))
        
        plt.suptitle(f'Optimization Strategy Comparison: {self.dataset_name.upper()}', 
                    fontsize=13, fontweight='bold', y=0.98)
        
        # Save figure
        if output_path is None:
            output_path = self.fps_dir / "optimization_comparison.png"
        
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"\nComparison visualization saved: {output_path}")
        plt.close()


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python visualize_optimization_comparison.py <dataset_name>")
        print("Example: python visualize_optimization_comparison.py dino")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    
    print("=" * 70)
    print(f"  CREATING OPTIMIZATION COMPARISON VISUALIZATION: {dataset_name.upper()}")
    print("=" * 70)
    print()
    
    visualizer = OptimizationComparisonVisualizer(dataset_name)
    visualizer.create_comparison_visualization()
    
    print("\nDone!")


if __name__ == "__main__":
    main()
