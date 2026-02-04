"""
Main frame generator for point reduction with display size reduction.

Clean, modular implementation supporting multiple reduction strategies.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from scipy.stats import gaussian_kde
import os
from typing import Optional, List

from reduction_strategy import ReductionStrategy
from point_reducer import (FPSOnlyReducer, FPSTopoOptReducer, FPSStatOptReducer,
                           FPSStatOptFinalReducer, FPSTopoOptFinalReducer)
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics

# Try to import topology packages
try:
    from ripser import ripser
    from persim import plot_diagrams
    TOPOLOGY_AVAILABLE = True
except ImportError:
    TOPOLOGY_AVAILABLE = False



class FrameGenerator:
    """
    Orchestrates frame generation for point reduction visualization.
    
    Supports multiple reduction strategies (FPS only, FPS+topo opt, FPS+stat opt).
    Handles display size reduction, error tracking, and visualization.
    """
    
    def __init__(
        self,
        dataset_name: str,
        strategy: ReductionStrategy,
        scatter_initial_size: float = 8.0,
        scatter_final_ratio: float = 0.5,
        panel_size: float = 4.0,
        final_fraction: float = 0.5,
        random_seed: int = 42
    ):
        """
        Initialize frame generator.
        
        Args:
            dataset_name: Name of dataset (e.g., 'dino')
            strategy: Reduction strategy to use
            scatter_initial_size: Initial scatterplot width (inches)
            scatter_final_ratio: Final size as fraction of initial
            panel_size: Fixed size for PD and stats panels
            final_fraction: Fraction of points to keep (0.5 = 50%)
            random_seed: Random seed for reproducibility
        """
        self.dataset_name = dataset_name
        self.strategy = strategy
        self.scatter_initial_size = scatter_initial_size
        self.scatter_final_ratio = scatter_final_ratio
        self.panel_size = panel_size
        self.final_fraction = final_fraction
        self.random_seed = random_seed
        
        # Calculate scatter height to maintain 16:9 aspect ratio
        self.scatter_aspect_ratio = 16.0 / 9.0
        self.scatter_initial_height = self.scatter_initial_size / self.scatter_aspect_ratio
        
        # Calculate total points to remove (needed for final-frame optimizers)
        data = pd.read_csv(f"data/{dataset_name}.csv")
        original_n_points = len(data)
        final_n_points = int(original_n_points * final_fraction)
        total_to_remove = original_n_points - final_n_points
        
        # Create reducer based on strategy
        # Note: Reduced iterations for faster processing. Topology optimization is slow.
        if strategy == ReductionStrategy.FPS_ONLY:
            self.reducer = FPSOnlyReducer(random_seed=random_seed)
        elif strategy == ReductionStrategy.FPS_TOPO_OPT:
            self.reducer = FPSTopoOptReducer(random_seed=random_seed, max_iterations=5)
        elif strategy == ReductionStrategy.FPS_STAT_OPT:
            self.reducer = FPSStatOptReducer(random_seed=random_seed, max_iterations=10)
        elif strategy == ReductionStrategy.FPS_STAT_OPT_FINAL:
            self.reducer = FPSStatOptFinalReducer(random_seed=random_seed, max_iterations=50, 
                                                  total_to_remove=total_to_remove)
        elif strategy == ReductionStrategy.FPS_TOPO_OPT_FINAL:
            self.reducer = FPSTopoOptFinalReducer(random_seed=random_seed, max_iterations=20,
                                                  total_to_remove=total_to_remove)
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
        
        self.error_calc = ErrorMetrics()
        
        # Set output directory based on strategy
        strategy_name = strategy.name
        self.output_dir = f"Result/{strategy_name}/{dataset_name}"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def load_data(self) -> np.ndarray:
        """Load dataset from CSV."""
        csv_path = f"data/{self.dataset_name}.csv"
        df = pd.read_csv(csv_path)
        return df[['x', 'y']].values
    
    def _save_frame_csv(self, points: np.ndarray, frame_num: int):
        """Save a frame as CSV."""
        df = pd.DataFrame(points, columns=['x', 'y'])
        csv_path = f"{self.output_dir}/frame_{frame_num:03d}.csv"
        df.to_csv(csv_path, index=False)
        return csv_path
    
    def generate_all_frames(self):
        """
        Generate all frames for the reduction process.
        
        Progressively removes points, reduces display size, and saves
        visualization frames.
        """
        print(f"\n{'='*70}")
        print(f"  FRAME GENERATION: {self.dataset_name.upper()}")
        print(f"  Strategy: {self.strategy.name}")
        print(f"{'='*70}")
        
        # Load data
        original_points = self.load_data()
        n_initial = len(original_points)
        n_final = int(n_initial * self.final_fraction)
        total_to_remove = n_initial - n_final
        
        print(f"\nDataset: {self.dataset_name}")
        print(f"Strategy: {self.strategy.name}")
        print(f"Output: {self.output_dir}")
        print(f"Original points: {n_initial}")
        print(f"Final points: {n_final} ({self.final_fraction*100:.0f}%)")
        print(f"Total to remove: {total_to_remove}")
        print(f"Scatterplot size: {self.scatter_initial_size}\" -> {self.scatter_initial_size*self.scatter_final_ratio}\"")
        print(f"Panel size: {self.panel_size}\" (fixed)")
        
        # Calculate removal schedule (1 point per step)
        removal_schedule = [1] * total_to_remove
        total_steps = len(removal_schedule)
        
        # Calculate size reduction per step
        scatter_size_step = (
            self.scatter_initial_size - 
            self.scatter_initial_size * self.scatter_final_ratio
        ) / total_to_remove
        
        # Initialize tracking
        current_points = original_points.copy()
        error_history = {'statistical': [], 'topological': [], 'density': []}
        stats_history = []
        point_counts = []
        pd_features_history = []
        metadata_history = []
        
        print(f"\n{'='*70}")
        print("  GENERATING FRAMES")
        print(f"{'='*70}")
        
        # Generate frames
        for step in range(total_steps + 1):
            print(f"\nFrame {step}/{total_steps}")
            
            # Calculate current scatterplot size (both width and height for 16:9)
            scatter_size = self.scatter_initial_size - step * scatter_size_step
            scatter_height = scatter_size / self.scatter_aspect_ratio
            
            # Calculate errors
            errors = self.reducer.calculate_errors(current_points, original_points)
            error_history['statistical'].append(errors['statistical'])
            error_history['topological'].append(errors['topological'])
            error_history['density'].append(errors['density'])
            
            stats_history.append(errors['curr_stats'])
            point_counts.append(len(current_points))
            
            # Calculate PD features
            pd_features = self._extract_pd_features(current_points)
            pd_features_history.append(pd_features)
            
            # Print progress
            print(f"  Points: {len(current_points)}")
            print(f"  Scatterplot size: {scatter_size:.2f}\"")
            print(f"  Statistical error: {errors['statistical']:.6f}")
            print(f"  Topological error: {errors['topological']:.6f}")
            if TOPOLOGY_AVAILABLE:
                print(f"  PD Features - H0: {pd_features['n_h0']}, H1: {pd_features['n_h1']}, Max H1 Pers: {pd_features['max_h1_pers']:.4f}")
            
            if step > 0 and len(pd_features_history) > 1:
                prev_stats = stats_history[-2]
                prev_pd = pd_features_history[-2]
                print(f"  Changes - dMean X: {errors['curr_stats']['mean_x']-prev_stats['mean_x']:+.4f}, dMean Y: {errors['curr_stats']['mean_y']-prev_stats['mean_y']:+.4f}")
                print(f"           dStd X: {errors['curr_stats']['std_x']-prev_stats['std_x']:+.4f}, dStd Y: {errors['curr_stats']['std_y']-prev_stats['std_y']:+.4f}")
                if TOPOLOGY_AVAILABLE:
                    print(f"           dH0: {pd_features['n_h0']-prev_pd['n_h0']:+d}, dH1: {pd_features['n_h1']-prev_pd['n_h1']:+d}")
            
            # Create and save visualization
            self._create_frame(
                step, current_points, original_points, scatter_size, scatter_height,
                errors, pd_features, stats_history, pd_features_history
            )
            
            # Also save as CSV
            self._save_frame_csv(current_points, step)
            
            print(f"  Saved: frame_{step:03d}.png + .csv")
            
            # Remove points for next step (if not last step)
            if step < total_steps:
                n_to_remove = removal_schedule[step]
                current_points, metadata = self.reducer.reduce_points(
                    current_points, original_points, n_to_remove
                )
                metadata_history.append(metadata)
        
        # Generate summary plots
        print(f"\n{'='*70}")
        print("  GENERATING SUMMARIES")
        print(f"{'='*70}")
        
        self._create_summary_plots(
            error_history, stats_history, point_counts,
            errors['orig_stats']
        )
        
        print("\n" + "=" * 70)
        print("  COMPLETE")
        print("=" * 70)
        print(f"\nFrames generated: {total_steps + 1}")
        print(f"Output directory: {self.output_dir}")
        print(f"Strategy: {self.strategy.name}")
        print(f"Final errors:")
        print(f"  Statistical: {error_history['statistical'][-1]:.6f}")
        print(f"  Topological: {error_history['topological'][-1]:.6f}")
        print(f"  Density: {error_history['density'][-1]:.6f}")
        print("=" * 70)
    
    def _extract_pd_features(self, points: np.ndarray) -> dict:
        """Extract persistence diagram features."""
        if not TOPOLOGY_AVAILABLE:
            return {'n_h0': 0, 'n_h1': 0, 'max_h1_pers': 0.0}
        
        try:
            result = ripser(points, maxdim=1)
            dgms = result["dgms"]
            
            # H0 features (connected components)
            h0_features = dgms[0][dgms[0][:, 1] < np.inf]
            n_h0 = len(h0_features)
            
            # H1 features (holes)
            h1_features = dgms[1][dgms[1][:, 1] < np.inf]
            n_h1 = len(h1_features)
            max_h1_pers = np.max(h1_features[:, 1] - h1_features[:, 0]) if n_h1 > 0 else 0.0
            
            return {'n_h0': n_h0, 'n_h1': n_h1, 'max_h1_pers': max_h1_pers}
        except:
            return {'n_h0': 0, 'n_h1': 0, 'max_h1_pers': 0.0}
    
    def _compute_density_map(self, points: np.ndarray, original_points: np.ndarray, grid_size: int = 50):
        """
        Compute 2D density heatmap for visualization.
        
        Args:
            points: Current points to compute density for
            original_points: Original points to determine grid bounds
            grid_size: Resolution of the grid
            
        Returns:
            X, Y, Z grids for heatmap plotting
        """
        try:
            # Define grid based on original data bounds
            x_min, x_max = original_points[:, 0].min() - 5, original_points[:, 0].max() + 5
            y_min, y_max = original_points[:, 1].min() - 5, original_points[:, 1].max() + 5
            
            # Create grid
            x_grid = np.linspace(x_min, x_max, grid_size)
            y_grid = np.linspace(y_min, y_max, grid_size)
            X, Y = np.meshgrid(x_grid, y_grid)
            
            # Compute density using KDE
            if len(points) > 1:
                kde = gaussian_kde(points.T)
                positions = np.vstack([X.ravel(), Y.ravel()])
                Z = kde(positions).reshape(X.shape)
            else:
                Z = np.zeros_like(X)
            
            return X, Y, Z
        except:
            # Fallback to simple histogram
            x_min, x_max = original_points[:, 0].min() - 5, original_points[:, 0].max() + 5
            y_min, y_max = original_points[:, 1].min() - 5, original_points[:, 1].max() + 5
            x_grid = np.linspace(x_min, x_max, grid_size)
            y_grid = np.linspace(y_min, y_max, grid_size)
            X, Y = np.meshgrid(x_grid, y_grid)
            Z = np.zeros_like(X)
            return X, Y, Z
    
    def _create_frame(
        self,
        step: int,
        current_points: np.ndarray,
        original_points: np.ndarray,
        scatter_size: float,
        scatter_height: float,
        errors: dict,
        pd_features: dict,
        stats_history: List[dict],
        pd_features_history: List[dict]
    ):
        """Create and save a single frame with scatterplot, PD, and stats."""
        if TOPOLOGY_AVAILABLE:
            # Full visualization with PD - 2x3 grid
            total_width = scatter_size + self.panel_size * 2
            fig = plt.figure(figsize=(total_width, scatter_height))
            gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.3,
                         width_ratios=[scatter_size, self.panel_size, self.panel_size],
                         height_ratios=[1, 1])
            
            # Scatterplot - scale point size with display size
            point_size = 20 * (scatter_size / self.scatter_initial_size) ** 2
            ax_scatter = fig.add_subplot(gs[:, 0])
            ax_scatter.scatter(current_points[:, 0], current_points[:, 1], s=point_size, alpha=0.7, color='#1f77b4')
            ax_scatter.set_title(f'Scatterplot\nPoints: {len(current_points)}\nSize: {scatter_size:.2f}" × {scatter_height:.2f}" (16:9)', fontsize=10)
            ax_scatter.grid(True, alpha=0.3)
            ax_scatter.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
            ax_scatter.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
            ax_scatter.set_xlabel('X', fontsize=9)
            ax_scatter.set_ylabel('Y', fontsize=9)
            
            # Persistence Diagram - keep fixed axis limits
            ax_pd = fig.add_subplot(gs[:, 1])
            try:
                result = ripser(current_points, maxdim=1)
                dgms = result["dgms"]
                
                # Get axis limits from initial frame (frame 0)
                if step == 0:
                    # Store initial PD limits for consistency across frames
                    if len(dgms[1]) > 0:
                        h1_finite = dgms[1][dgms[1][:, 1] < np.inf]
                        h0_finite = dgms[0][dgms[0][:, 1] < np.inf]
                        
                        if len(h1_finite) > 0:
                            max_val = max(h1_finite[:, 1].max(), h0_finite[:, 1].max())
                        else:
                            max_val = h0_finite[:, 1].max()
                        
                        # Validate and store
                        if np.isfinite(max_val) and max_val > 0:
                            self.pd_xlim = self.pd_ylim = max_val * 1.1
                        else:
                            self.pd_xlim = self.pd_ylim = 100.0  # default fallback
                    else:
                        h0_finite = dgms[0][dgms[0][:, 1] < np.inf]
                        if len(h0_finite) > 0:
                            max_val = h0_finite[:, 1].max()
                            self.pd_xlim = self.pd_ylim = max_val * 1.1 if np.isfinite(max_val) else 100.0
                        else:
                            self.pd_xlim = self.pd_ylim = 100.0
                
                plot_diagrams(dgms, show=False, ax=ax_pd)
                
                # Apply fixed limits with extra padding to avoid H0 points touching borders
                if hasattr(self, 'pd_xlim') and np.isfinite(self.pd_xlim):
                    padding = self.pd_xlim * 0.05  # 5% padding
                    ax_pd.set_xlim([-padding, self.pd_xlim + padding])
                    ax_pd.set_ylim([-padding, self.pd_ylim + padding])
                
                ax_pd.set_title(f'Persistence Diagram\nH0: {pd_features["n_h0"]}, H1: {pd_features["n_h1"]}', fontsize=10)
                ax_pd.set_xlabel('Birth', fontsize=9)
                ax_pd.set_ylabel('Death', fontsize=9)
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
            
            # Statistics Panel (top right)
            ax_stats = fig.add_subplot(gs[0, 2])
            ax_stats.set_xlim(0, 1)
            ax_stats.set_ylim(0, 1)
            ax_stats.axis('off')
            orig_stats = errors['orig_stats']
            curr_stats = errors['curr_stats']
            
            # Enhanced statistics display
            stats_text = f"═══ STATISTICS ═══\n\n"
            stats_text += f"Points: {len(current_points)}/{len(original_points)}\n"
            stats_text += f"  ({100*len(current_points)/len(original_points):.1f}% remaining)\n\n"
            stats_text += f"Mean:\n"
            stats_text += f"  X: {orig_stats['mean_x']:.2f} → {curr_stats['mean_x']:.2f}\n"
            stats_text += f"  Y: {orig_stats['mean_y']:.2f} → {curr_stats['mean_y']:.2f}\n\n"
            stats_text += f"Std Dev:\n"
            stats_text += f"  X: {orig_stats['std_x']:.2f} → {curr_stats['std_x']:.2f}\n"
            stats_text += f"  Y: {orig_stats['std_y']:.2f} → {curr_stats['std_y']:.2f}\n\n"
            stats_text += f"Correlation:\n"
            stats_text += f"  {orig_stats['correlation']:.4f} → {curr_stats['correlation']:.4f}"
            
            ax_stats.text(0.05, 0.98, stats_text, fontsize=7.5, family='monospace',
                         verticalalignment='top', transform=ax_stats.transAxes,
                         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
            
            # Error Metrics Panel (bottom right)
            ax_errors = fig.add_subplot(gs[1, 2])
            ax_errors.set_xlim(0, 1)
            ax_errors.set_ylim(0, 1)
            ax_errors.axis('off')
            
            # Enhanced error display
            error_text = f"═══ ERRORS ═══\n\n"
            error_text += f"Statistical:\n"
            error_text += f"  {errors['statistical']:.6f}\n\n"
            error_text += f"Topological:\n"
            error_text += f"  {errors['topological']:.6f}\n\n"
            error_text += f"Density:\n"
            error_text += f"  {errors['density']:.6f}\n\n"
            
            if step > 0:
                prev_stats = stats_history[-2]
                prev_pd = pd_features_history[-2]
                error_text += f"═══ CHANGES ═══\n\n"
                error_text += f"ΔMean:\n"
                error_text += f"  X: {curr_stats['mean_x']-prev_stats['mean_x']:+.4f}\n"
                error_text += f"  Y: {curr_stats['mean_y']-prev_stats['mean_y']:+.4f}\n\n"
                error_text += f"ΔStd:\n"
                error_text += f"  X: {curr_stats['std_x']-prev_stats['std_x']:+.4f}\n"
                error_text += f"  Y: {curr_stats['std_y']-prev_stats['std_y']:+.4f}\n\n"
                error_text += f"ΔTopology:\n"
                error_text += f"  H0: {pd_features['n_h0']-prev_pd['n_h0']:+d}\n"
                error_text += f"  H1: {pd_features['n_h1']-prev_pd['n_h1']:+d}"
            
            ax_errors.text(0.05, 0.98, error_text, fontsize=7.5, family='monospace',
                          verticalalignment='top', transform=ax_errors.transAxes,
                          bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.3))
        
        else:
            # Simple visualization without PD
            total_width = scatter_size + self.panel_size
            fig = plt.figure(figsize=(total_width, scatter_height))
            gs = GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3,
                         width_ratios=[scatter_size, self.panel_size],
                         height_ratios=[1, 1])
            
            # Scatterplot - scale point size with display size
            point_size = 20 * (scatter_size / self.scatter_initial_size) ** 2
            ax_scatter = fig.add_subplot(gs[:, 0])
            ax_scatter.scatter(current_points[:, 0], current_points[:, 1], s=point_size, alpha=0.7)
            ax_scatter.set_title(f'Scatterplot - {self.strategy.name}\nPoints: {len(current_points)}\nSize: {scatter_size:.2f}" × {scatter_height:.2f}" (16:9)', fontsize=10)
            ax_scatter.grid(True, alpha=0.3)
            ax_scatter.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
            ax_scatter.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
            
            # Statistics
            ax_stats = fig.add_subplot(gs[0, 1])
            ax_stats.set_xlim(0, 1)
            ax_stats.set_ylim(0, 1)
            ax_stats.axis('off')
            orig_stats = errors['orig_stats']
            curr_stats = errors['curr_stats']
            stats_text = f"STATISTICS\n"
            stats_text += f"Points: {len(current_points)}/{len(original_points)}\n"
            stats_text += f"Mean X: {orig_stats['mean_x']:.2f}->{curr_stats['mean_x']:.2f}\n"
            stats_text += f"Mean Y: {orig_stats['mean_y']:.2f}->{curr_stats['mean_y']:.2f}\n"
            stats_text += f"Std X: {orig_stats['std_x']:.2f}->{curr_stats['std_x']:.2f}\n"
            stats_text += f"Std Y: {orig_stats['std_y']:.2f}->{curr_stats['std_y']:.2f}"
            ax_stats.text(0.05, 0.98, stats_text, fontsize=7, family='monospace',
                         verticalalignment='top', transform=ax_stats.transAxes)
            
            # Changes/Errors
            ax_changes = fig.add_subplot(gs[1, 1])
            ax_changes.set_xlim(0, 1)
            ax_changes.set_ylim(0, 1)
            ax_changes.axis('off')
            if step > 0:
                prev_stats = stats_history[-2]
                change_text = f"CHANGES\n"
                change_text += f"dMean X: {curr_stats['mean_x']-prev_stats['mean_x']:+.4f}\n"
                change_text += f"dMean Y: {curr_stats['mean_y']-prev_stats['mean_y']:+.4f}\n"
                change_text += f"dStd X: {curr_stats['std_x']-prev_stats['std_x']:+.4f}\n"
                change_text += f"dStd Y: {curr_stats['std_y']-prev_stats['std_y']:+.4f}\n"
                change_text += f"Stat Err: {errors['statistical']:.6f}\n"
                change_text += f"Dens Err: {errors['density']:.6f}"
            else:
                change_text = f"ERRORS\n"
                change_text += f"Stat: {errors['statistical']:.6f}\n"
                change_text += f"Dens: {errors['density']:.6f}"
            ax_changes.text(0.05, 0.98, change_text, fontsize=7, family='monospace',
                          verticalalignment='top', transform=ax_changes.transAxes)
        
        # Save frame
        filename = f"{self.output_dir}/frame_{step:03d}.png"
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close(fig)
    
    def _create_summary_plots(
        self,
        error_history: dict,
        stats_history: List[dict],
        point_counts: List[int],
        orig_stats: dict
    ):
        """Create summary plots showing error and statistics progression."""
        # Error progression
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Statistical error
        axes[0, 0].plot(range(len(error_history['statistical'])), 
                        error_history['statistical'], 'o-', linewidth=2, color='blue')
        axes[0, 0].set_xlabel('Frame')
        axes[0, 0].set_ylabel('Statistical Error')
        axes[0, 0].set_title(f'Statistical Error - {self.strategy.name}')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Topological error
        if TOPOLOGY_AVAILABLE:
            axes[0, 1].plot(range(len(error_history['topological'])), 
                            error_history['topological'], 'o-', linewidth=2, color='orange')
            axes[0, 1].set_xlabel('Frame')
            axes[0, 1].set_ylabel('Topological Error')
            axes[0, 1].set_title('Topological Error')
            axes[0, 1].grid(True, alpha=0.3)
        else:
            axes[0, 1].text(0.5, 0.5, 'Topology not available', ha='center', va='center')
            axes[0, 1].set_title('Topological Error (N/A)')
        
        # Density error
        axes[1, 0].plot(range(len(error_history['density'])), 
                        error_history['density'], 'o-', linewidth=2, color='green')
        axes[1, 0].set_xlabel('Frame')
        axes[1, 0].set_ylabel('Density Error')
        axes[1, 0].set_title('Density Error')
        axes[1, 0].grid(True, alpha=0.3)
        
        # Point count
        axes[1, 1].plot(range(len(point_counts)), point_counts, 'o-', linewidth=2, color='red')
        axes[1, 1].set_xlabel('Frame')
        axes[1, 1].set_ylabel('Number of Points')
        axes[1, 1].set_title('Point Count')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/summary_errors.png", dpi=150, bbox_inches='tight')
        plt.close()
        print("  Saved: summary_errors.png")
        
        # Statistics progression
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        frames = range(len(stats_history))
        mean_x = [s['mean_x'] for s in stats_history]
        mean_y = [s['mean_y'] for s in stats_history]
        std_x = [s['std_x'] for s in stats_history]
        std_y = [s['std_y'] for s in stats_history]
        
        axes[0, 0].plot(frames, mean_x, 'o-', linewidth=2)
        axes[0, 0].axhline(y=orig_stats['mean_x'], color='r', linestyle='--', label='Original')
        axes[0, 0].set_xlabel('Frame')
        axes[0, 0].set_ylabel('Mean X')
        axes[0, 0].set_title(f'Mean X - {self.strategy.name}')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        axes[0, 1].plot(frames, mean_y, 'o-', linewidth=2)
        axes[0, 1].axhline(y=orig_stats['mean_y'], color='r', linestyle='--', label='Original')
        axes[0, 1].set_xlabel('Frame')
        axes[0, 1].set_ylabel('Mean Y')
        axes[0, 1].set_title('Mean Y')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        axes[1, 0].plot(frames, std_x, 'o-', linewidth=2)
        axes[1, 0].axhline(y=orig_stats['std_x'], color='r', linestyle='--', label='Original')
        axes[1, 0].set_xlabel('Frame')
        axes[1, 0].set_ylabel('Std X')
        axes[1, 0].set_title('Standard Deviation X')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        axes[1, 1].plot(frames, std_y, 'o-', linewidth=2)
        axes[1, 1].axhline(y=orig_stats['std_y'], color='r', linestyle='--', label='Original')
        axes[1, 1].set_xlabel('Frame')
        axes[1, 1].set_ylabel('Std Y')
        axes[1, 1].set_title('Standard Deviation Y')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/summary_statistics.png", dpi=150, bbox_inches='tight')
        plt.close()
        print("  Saved: summary_statistics.png")


def main():
    """Main entry point for frame generation."""
    # All available datasets
    datasets = [
        "dino", "bullseye", "circle", "star", "x",
        "dots", "h_lines", "v_lines", "wide_lines", "high_lines",
        "slant_up", "slant_down", "slant", "big_slant",
        "down_parab", "random"
    ]
    # datasets = ["dino"]
    
    # All strategies
    strategies = [
        ReductionStrategy.FPS_ONLY,
        ReductionStrategy.FPS_TOPO_OPT,
        ReductionStrategy.FPS_STAT_OPT,
        ReductionStrategy.FPS_STAT_OPT_FINAL,
        ReductionStrategy.FPS_TOPO_OPT_FINAL
    ]
    
    print("=" * 70)
    print("  POINT REDUCTION WITH DISPLAY SIZE REDUCTION")
    print("  Clean Modular Implementation")
    print("=" * 70)
    print(f"\nTopology packages: {'Available' if TOPOLOGY_AVAILABLE else 'Not available'}")
    print(f"Datasets: {len(datasets)}")
    print(f"Strategies: {len(strategies)}")
    print(f"Total combinations: {len(datasets) * len(strategies)}")
    
    # Process all datasets with all strategies
    total_combinations = len(datasets) * len(strategies)
    current = 0
    
    for dataset in datasets:
        for strategy in strategies:
            current += 1
            print(f"\n{'=' * 70}")
            print(f"[{current}/{total_combinations}] Processing: {dataset} with {strategy.name}")
            print(f"{'=' * 70}")
            
            try:
                generator = FrameGenerator(
                    dataset_name=dataset,
                    strategy=strategy,
                    scatter_initial_size=8.0,
                    scatter_final_ratio=0.5,
                    panel_size=4.0,
                    final_fraction=0.5,
                    random_seed=42
                )
                
                generator.generate_all_frames()
                print(f"✓ Successfully completed {dataset} with {strategy.name}")
                
            except Exception as e:
                print(f"✗ ERROR processing {dataset} with {strategy.name}: {e}")
                import traceback
                traceback.print_exc()
                print(f"Continuing with next combination...")
    
    print("\n" + "=" * 70)
    print(f"  ALL PROCESSING COMPLETE")
    print(f"  Processed {current} combinations")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
