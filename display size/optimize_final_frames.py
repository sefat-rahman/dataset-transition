"""
Final Frame Optimizer

Takes the final FPS frame and creates 3 optimized versions.
Reads from existing FPS frames and outputs optimized CSVs + PNGs.
Uses same rich visualization as FPS frames (scatterplot + PD + stats).
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import os
from typing import Dict
from error_type import ErrorType
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from perturbator import Perturbator

# Try to import topology packages
try:
    from ripser import ripser
    from persim import plot_diagrams
    TOPOLOGY_AVAILABLE = True
except ImportError:
    TOPOLOGY_AVAILABLE = False


def optimize_final_frames(
    dataset_name: str, 
    num_frames: int,
    scatter_initial_size: float = 8.0,
    scatter_final_ratio: float = 0.5,
    panel_size: float = 4.0
):
    """
    Optimize the final frame from FPS removal.
    
    Args:
        dataset_name: Name of the dataset
        num_frames: Total number of frames (for finding the final frame)
        scatter_initial_size: Initial scatterplot width (inches)
        scatter_final_ratio: Final size as fraction of initial
        panel_size: Fixed size for PD and stats panels
    """
    # Calculate scatter dimensions (16:9 aspect ratio)
    scatter_aspect_ratio = 16.0 / 9.0
    scatter_final_size = scatter_initial_size * scatter_final_ratio
    scatter_final_height = scatter_final_size / scatter_aspect_ratio
    
    print(f"\n{'='*70}")
    print(f"  FINAL FRAME OPTIMIZER: {dataset_name.upper()}")
    print(f"{'='*70}")
    
    # Paths
    result_dir = f"Result/FPS_ONLY/{dataset_name}"
    
    # Load original data
    original_df = pd.read_csv(f"data/{dataset_name}.csv")
    original_points = original_df[['x', 'y']].values
    
    # Load final FPS frame
    final_frame_num = num_frames - 1
    final_fps_path = f"{result_dir}/frame_{final_frame_num:03d}.csv"
    
    if not os.path.exists(final_fps_path):
        print(f"ERROR: Final frame not found: {final_fps_path}")
        print(f"Please run FPS_ONLY strategy first to generate frames.")
        return
    
    final_fps_df = pd.read_csv(final_fps_path)
    final_fps_points = final_fps_df[['x', 'y']].values
    
    print(f"\nDataset: {dataset_name}")
    print(f"Original points: {len(original_points)}")
    print(f"Final FPS points: {len(final_fps_points)}")
    print(f"Input: {final_fps_path}")
    print(f"Output: {result_dir}")
    
    # Wrap in ScatterplotData
    original_data = ScatterplotData(original_points.copy())
    final_fps_data = ScatterplotData(final_fps_points.copy())
    
    # Tools
    error_calc = ErrorMetrics()
    perturbator = Perturbator(magnitude_percent=5.0, random_seed=42)
    
    # Calculate errors before optimization
    stat_errors_before = error_calc.compare_datasets(original_data, final_fps_data)
    topo_errors_before = error_calc.compare_datasets_with_topology(original_data, final_fps_data)
    dens_errors_before = error_calc.calculate_density_errors(
        original_points, final_fps_points, grid_size=(10, 10)
    )
    
    print(f"\nErrors BEFORE optimization (FPS only):")
    print(f"  Statistical: {stat_errors_before['normalized_error']:.6f}")
    print(f"  Topological: {topo_errors_before['topological_error']:.6f}")
    print(f"  Density: {error_calc.normalize_density_error(dens_errors_before):.6f}")
    
    # Save FPS-only result
    fps_only_csv = f"{result_dir}/final_fps_only.csv"
    fps_only_png = f"{result_dir}/final_fps_only.png"
    final_fps_df.to_csv(fps_only_csv, index=False)
    
    # Calculate errors for visualization
    fps_errors_dict = {
        'statistical': stat_errors_before['normalized_error'],
        'topological': topo_errors_before['topological_error'],
        'density': error_calc.normalize_density_error(dens_errors_before),
        'orig_stats': original_data.get_stats(),
        'curr_stats': final_fps_data.get_stats()
    }
    _create_visualization(final_fps_points, original_points, dataset_name, "FPS Only", 
                         fps_only_png, fps_errors_dict, scatter_final_size, scatter_final_height, panel_size, scatter_initial_size)
    
    print(f"\n[FPS Only] Saved:")
    print(f"  CSV: {fps_only_csv}")
    print(f"  PNG: {fps_only_png}")
    
    results = {}
    
    # Optimization 1: Statistical
    print(f"\n{'='*70}")
    print("  OPTIMIZATION 1: STATISTICAL ERROR")
    print(f"{'='*70}")
    
    stat_optimized_data = ScatterplotData(final_fps_points.copy())
    optimized, stats = perturbator.optimize_perturbation(
        current_data=stat_optimized_data,
        original_data=original_data,
        error_type=ErrorType.STATISTICAL,
        n_attempts=50,
        grid_size=(10, 10)
    )
    
    stat_csv = f"{result_dir}/final_stat_opt.csv"
    stat_png = f"{result_dir}/final_stat_opt.png"
    pd.DataFrame(optimized.current_points, columns=['x', 'y']).to_csv(stat_csv, index=False)
    
    # Calculate errors for visualization
    stat_opt_data = ScatterplotData(optimized.current_points)
    stat_errors_after = error_calc.compare_datasets(original_data, stat_opt_data)
    topo_errors_after = error_calc.compare_datasets_with_topology(original_data, stat_opt_data)
    dens_errors_after = error_calc.calculate_density_errors(
        original_points, optimized.current_points, grid_size=(10, 10)
    )
    
    stat_errors_dict = {
        'statistical': stat_errors_after['normalized_error'],
        'topological': topo_errors_after['topological_error'],
        'density': error_calc.normalize_density_error(dens_errors_after),
        'orig_stats': original_data.get_stats(),
        'curr_stats': stat_opt_data.get_stats()
    }
    _create_visualization(optimized.current_points, original_points, dataset_name, "Statistical Optimization", 
                         stat_png, stat_errors_dict, scatter_final_size, scatter_final_height, panel_size, scatter_initial_size)
    
    print(f"\n✓ Statistical optimization complete")
    print(f"  Initial error: {stats['initial_error']:.6f}")
    print(f"  Best error: {stats['best_error']:.6f}")
    print(f"  Improvement: {stats['improvement_percent']:.1f}%")
    print(f"  CSV: {stat_csv}")
    print(f"  PNG: {stat_png}")
    
    results['statistical'] = stats
    
    # Optimization 2: Topological
    print(f"\n{'='*70}")
    print("  OPTIMIZATION 2: TOPOLOGICAL ERROR")
    print(f"{'='*70}")
    
    topo_optimized_data = ScatterplotData(final_fps_points.copy())
    optimized, stats = perturbator.optimize_perturbation(
        current_data=topo_optimized_data,
        original_data=original_data,
        error_type=ErrorType.TOPOLOGICAL,
        n_attempts=20,
        grid_size=(10, 10)
    )
    
    topo_csv = f"{result_dir}/final_topo_opt.csv"
    topo_png = f"{result_dir}/final_topo_opt.png"
    pd.DataFrame(optimized.current_points, columns=['x', 'y']).to_csv(topo_csv, index=False)
    
    # Calculate errors for visualization
    topo_opt_data = ScatterplotData(optimized.current_points)
    stat_errors_after = error_calc.compare_datasets(original_data, topo_opt_data)
    topo_errors_after = error_calc.compare_datasets_with_topology(original_data, topo_opt_data)
    dens_errors_after = error_calc.calculate_density_errors(
        original_points, optimized.current_points, grid_size=(10, 10)
    )
    
    topo_errors_dict = {
        'statistical': stat_errors_after['normalized_error'],
        'topological': topo_errors_after['topological_error'],
        'density': error_calc.normalize_density_error(dens_errors_after),
        'orig_stats': original_data.get_stats(),
        'curr_stats': topo_opt_data.get_stats()
    }
    _create_visualization(optimized.current_points, original_points, dataset_name, "Topological Optimization", 
                         topo_png, topo_errors_dict, scatter_final_size, scatter_final_height, panel_size, scatter_initial_size)
    
    print(f"\n✓ Topological optimization complete")
    print(f"  Initial error: {stats['initial_error']:.6f}")
    print(f"  Best error: {stats['best_error']:.6f}")
    print(f"  Improvement: {stats['improvement_percent']:.1f}%")
    print(f"  CSV: {topo_csv}")
    print(f"  PNG: {topo_png}")
    
    results['topological'] = stats
    
    # Optimization 3: Density
    print(f"\n{'='*70}")
    print("  OPTIMIZATION 3: DENSITY ERROR")
    print(f"{'='*70}")
    
    dens_optimized_data = ScatterplotData(final_fps_points.copy())
    optimized, stats = perturbator.optimize_perturbation(
        current_data=dens_optimized_data,
        original_data=original_data,
        error_type=ErrorType.DENSITY,
        n_attempts=30,
        grid_size=(10, 10)
    )
    
    dens_csv = f"{result_dir}/final_density_opt.csv"
    dens_png = f"{result_dir}/final_density_opt.png"
    pd.DataFrame(optimized.current_points, columns=['x', 'y']).to_csv(dens_csv, index=False)
    
    # Calculate errors for visualization
    dens_opt_data = ScatterplotData(optimized.current_points)
    stat_errors_after = error_calc.compare_datasets(original_data, dens_opt_data)
    topo_errors_after = error_calc.compare_datasets_with_topology(original_data, dens_opt_data)
    dens_errors_after = error_calc.calculate_density_errors(
        original_points, optimized.current_points, grid_size=(10, 10)
    )
    
    dens_errors_dict = {
        'statistical': stat_errors_after['normalized_error'],
        'topological': topo_errors_after['topological_error'],
        'density': error_calc.normalize_density_error(dens_errors_after),
        'orig_stats': original_data.get_stats(),
        'curr_stats': dens_opt_data.get_stats()
    }
    _create_visualization(optimized.current_points, original_points, dataset_name, "Density Optimization", 
                         dens_png, dens_errors_dict, scatter_final_size, scatter_final_height, panel_size, scatter_initial_size)
    
    print(f"\n✓ Density optimization complete")
    print(f"  Initial error: {stats['initial_error']:.6f}")
    print(f"  Best error: {stats['best_error']:.6f}")
    print(f"  Improvement: {stats['improvement_percent']:.1f}%")
    print(f"  CSV: {dens_csv}")
    print(f"  PNG: {dens_png}")
    
    results['density'] = stats
    
    # Summary
    print(f"\n{'='*70}")
    print("  OPTIMIZATION COMPLETE")
    print(f"{'='*70}")
    print(f"\nDataset: {dataset_name}")
    print(f"Output: {result_dir}")
    print(f"\nOptimization Results:")
    for opt_type, stats in results.items():
        print(f"  {opt_type.title()}:")
        print(f"    Error: {stats['initial_error']:.6f} → {stats['best_error']:.6f}")
        print(f"    Improvement: {stats['improvement_percent']:.1f}%")
    print(f"\n{'='*70}")
    
    return results


def _create_visualization(points, original_points, dataset_name, title, output_path, errors_dict, scatter_size, scatter_height, panel_size, scatter_initial_size):
    """
    Create rich visualization like generate_frames.py.
    
    Args:
        points: Current points to visualize
        original_points: Original full dataset
        dataset_name: Name of dataset
        title: Title for visualization (e.g., "FPS Only", "Statistical Optimization")
        output_path: Where to save PNG
        errors_dict: Dictionary with 'statistical', 'topological', 'density', 'orig_stats', 'curr_stats'
        scatter_size: Width of scatterplot panel (final size, e.g., 4.0)
        scatter_height: Height of scatterplot panel (maintains 16:9 ratio)
        panel_size: Size of PD and stats panels (e.g., 4.0)
        scatter_initial_size: Initial scatterplot size (for point scaling, e.g., 8.0)
    """
    # Calculate point size to scale with display size
    point_size = 20 * (scatter_size / scatter_initial_size) ** 2
    
    if TOPOLOGY_AVAILABLE:
        # Full visualization with PD
        total_width = scatter_size + panel_size * 2
        fig = plt.figure(figsize=(total_width, scatter_height))
        gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.3,
                     width_ratios=[scatter_size, panel_size, panel_size],
                     height_ratios=[1, 1])
        
        # Scatterplot with scaled point size
        ax_scatter = fig.add_subplot(gs[:, 0])
        ax_scatter.scatter(points[:, 0], points[:, 1], s=point_size, alpha=0.7)
        ax_scatter.set_title(f'Scatterplot - {title}\n{dataset_name}\nPoints: {len(points)}\nSize: {scatter_size:.2f}" × {scatter_height:.2f}" (16:9)', fontsize=10)
        ax_scatter.grid(True, alpha=0.3)
        ax_scatter.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
        ax_scatter.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
        
        # Persistence Diagram with fixed axis limits
        ax_pd = fig.add_subplot(gs[:, 1])
        try:
            result = ripser(points, maxdim=1)
            dgms = result["dgms"]
            
            # Calculate fixed PD limits based on finite values only
            h0_finite = dgms[0][dgms[0][:, 1] < np.inf]
            h1_finite = dgms[1][dgms[1][:, 1] < np.inf]
            
            if len(h1_finite) > 0:
                max_val = max(h1_finite[:, 1].max(), h0_finite[:, 1].max())
            elif len(h0_finite) > 0:
                max_val = h0_finite[:, 1].max()
            else:
                max_val = 100.0  # fallback
            
            # Validate and set limits
            if np.isfinite(max_val) and max_val > 0:
                pd_limit = max_val * 1.1
            else:
                pd_limit = 100.0
            
            plot_diagrams(dgms, show=False, ax=ax_pd)
            
            # Only set limits if they're valid
            if np.isfinite(pd_limit):
                ax_pd.set_xlim([0, pd_limit])
                ax_pd.set_ylim([0, pd_limit])
            
            # Count PD features
            n_h0 = len(h0_finite)
            n_h1 = len(h1_finite)
            
            ax_pd.set_title(f'Persistence Diagram\nH0: {n_h0}, H1: {n_h1}', fontsize=10)
        except Exception as e:
            # Clear the axis and display error cleanly
            ax_pd.clear()
            ax_pd.set_xlim(0, 1)
            ax_pd.set_ylim(0, 1)
            ax_pd.axis('off')
            error_msg = str(e)[:60]
            ax_pd.text(0.5, 0.5, f'PD Error:\n{error_msg}', 
                      ha='center', va='center', fontsize=8,
                      bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax_pd.set_title('Persistence Diagram (Error)', fontsize=10)
        
        # Statistics
        ax_stats = fig.add_subplot(gs[0, 2])
        ax_stats.set_xlim(0, 1)
        ax_stats.set_ylim(0, 1)
        ax_stats.axis('off')
        orig_stats = errors_dict['orig_stats']
        curr_stats = errors_dict['curr_stats']
        stats_text = f"STATISTICS\n"
        stats_text += f"Points: {len(points)}/{len(original_points)}\n"
        stats_text += f"Mean X: {orig_stats['mean_x']:.2f}->{curr_stats['mean_x']:.2f}\n"
        stats_text += f"Mean Y: {orig_stats['mean_y']:.2f}->{curr_stats['mean_y']:.2f}\n"
        stats_text += f"Std X: {orig_stats['std_x']:.2f}->{curr_stats['std_x']:.2f}\n"
        stats_text += f"Std Y: {orig_stats['std_y']:.2f}->{curr_stats['std_y']:.2f}\n"
        stats_text += f"Corr: {orig_stats['correlation']:.2f}->{curr_stats['correlation']:.2f}"
        ax_stats.text(0.05, 0.98, stats_text, fontsize=7, family='monospace',
                     verticalalignment='top', transform=ax_stats.transAxes)
        
        # Errors
        ax_errors = fig.add_subplot(gs[1, 2])
        ax_errors.set_xlim(0, 1)
        ax_errors.set_ylim(0, 1)
        ax_errors.axis('off')
        error_text = f"ERRORS\n"
        error_text += f"Stat: {errors_dict['statistical']:.6f}\n"
        error_text += f"Topo: {errors_dict['topological']:.6f}\n"
        error_text += f"Dens: {errors_dict['density']:.6f}"
        ax_errors.text(0.05, 0.98, error_text, fontsize=7, family='monospace',
                      verticalalignment='top', transform=ax_errors.transAxes)
    
    else:
        # Simple visualization without PD
        total_width = scatter_size + panel_size
        fig = plt.figure(figsize=(total_width, scatter_height))
        gs = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3,
                     width_ratios=[scatter_size, panel_size],
                     height_ratios=[1, 1])
        
        # Scatterplot with scaled point size
        point_size = 20 * (scatter_size / scatter_initial_size) ** 2
        ax_scatter = fig.add_subplot(gs[:, 0])
        ax_scatter.scatter(points[:, 0], points[:, 1], s=point_size, alpha=0.7)
        ax_scatter.set_title(f'Scatterplot - {title}\n{dataset_name}\nPoints: {len(points)}\nSize: {scatter_size:.2f}" × {scatter_height:.2f}" (16:9)', fontsize=10)
        ax_scatter.grid(True, alpha=0.3)
        ax_scatter.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
        ax_scatter.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
        
        # Statistics
        ax_stats = fig.add_subplot(gs[0, 1])
        ax_stats.set_xlim(0, 1)
        ax_stats.set_ylim(0, 1)
        ax_stats.axis('off')
        orig_stats = errors_dict['orig_stats']
        curr_stats = errors_dict['curr_stats']
        stats_text = f"STATISTICS\n"
        stats_text += f"Points: {len(points)}/{len(original_points)}\n"
        stats_text += f"Mean X: {orig_stats['mean_x']:.2f}->{curr_stats['mean_x']:.2f}\n"
        stats_text += f"Mean Y: {orig_stats['mean_y']:.2f}->{curr_stats['mean_y']:.2f}\n"
        stats_text += f"Std X: {orig_stats['std_x']:.2f}->{curr_stats['std_x']:.2f}\n"
        stats_text += f"Std Y: {orig_stats['std_y']:.2f}->{curr_stats['std_y']:.2f}\n"
        stats_text += f"Corr: {orig_stats['correlation']:.2f}->{curr_stats['correlation']:.2f}"
        ax_stats.text(0.05, 0.98, stats_text, fontsize=7, family='monospace',
                     verticalalignment='top', transform=ax_stats.transAxes)
        
        # Errors
        ax_errors = fig.add_subplot(gs[1, 1])
        ax_errors.set_xlim(0, 1)
        ax_errors.set_ylim(0, 1)
        ax_errors.axis('off')
        error_text = f"ERRORS\n"
        error_text += f"Stat: {errors_dict['statistical']:.6f}\n"
        error_text += f"Dens: {errors_dict['density']:.6f}"
        ax_errors.text(0.05, 0.98, error_text, fontsize=7, family='monospace',
                      verticalalignment='top', transform=ax_errors.transAxes)
    
    # Save
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def main():
    """Optimize final frames for all datasets."""
    datasets = [
        "dino", "bullseye", "circle", "star", "x",
        "dots", "h_lines", "v_lines", "wide_lines", "high_lines",
        "slant_up", "slant_down", "slant", "big_slant",
        "down_parab", "random"
    ]
    
    # For each dataset, determine number of frames
    # Assuming 50% reduction and 1 point per step
    dataset_info = {}
    for ds in datasets:
        df = pd.read_csv(f"data/{ds}.csv")
        n_original = len(df)
        n_final = int(n_original * 0.5)
        n_frames = n_original - n_final + 1  # +1 for frame 0
        dataset_info[ds] = n_frames
    
    print("="*70)
    print("  FINAL FRAME OPTIMIZER - BATCH MODE")
    print("="*70)
    print(f"\nDatasets to process: {len(datasets)}")
    
    for i, dataset in enumerate(datasets, 1):
        print(f"\n{'='*70}")
        print(f"[{i}/{len(datasets)}] Processing: {dataset}")
        print(f"{'='*70}")
        
        try:
            results = optimize_final_frames(dataset, dataset_info[dataset])
            print(f"\n✓ Successfully completed {dataset}")
        except Exception as e:
            print(f"\n✗ ERROR processing {dataset}: {e}")
            import traceback
            traceback.print_exc()
            print(f"Continuing with next dataset...")
    
    print("\n" + "="*70)
    print("  ALL OPTIMIZATIONS COMPLETE")
    print("="*70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
