"""
Visualizer: Create visual representations of scatterplot data.

This class handles all visualization tasks including rendering scatterplots,
displaying statistics, persistence diagrams, and saving frames for animations.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.axes import Axes
import numpy as np
from typing import Optional, Tuple, Dict, List
from pathlib import Path

from scatterplot_data import ScatterplotData


class Visualizer:
    """
    Visualization manager for scatterplot data.
    
    Generates matplotlib figures with scatterplots and statistical annotations.
    """
    
    def __init__(self, figsize: Tuple[float, float] = (10, 8), dpi: int = 100):
        """
        Initialize visualizer.
        
        Args:
            figsize: Figure size in inches (width, height)
            dpi: Dots per inch for rendering
        """
        self.figsize = figsize
        self.dpi = dpi
        self.fig: Optional[Figure] = None
        self.ax: Optional[Axes] = None
    
    def create_figure(self) -> Tuple[Figure, Axes]:
        """
        Create a new figure and axes.
        
        Returns:
            Tuple of (figure, axes)
        """
        self.fig, self.ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
        return self.fig, self.ax
    
    def plot_scatterplot(self, 
                        data: ScatterplotData,
                        title: str = "Scatterplot",
                        show_stats: bool = True,
                        color: str = 'steelblue',
                        alpha: float = 0.6,
                        size: float = 50,
                        xlim: Optional[Tuple[float, float]] = None,
                        ylim: Optional[Tuple[float, float]] = None) -> Tuple[Figure, Axes]:
        """
        Plot a scatterplot with optional statistics.
        
        Args:
            data: ScatterplotData object to visualize
            title: Plot title
            show_stats: Whether to display statistical properties on plot
            color: Point color
            alpha: Point transparency (0-1)
            size: Point size
            xlim: Optional x-axis limits (min, max)
            ylim: Optional y-axis limits (min, max)
            
        Returns:
            Tuple of (figure, axes)
        """
        # Create figure if needed
        if self.fig is None or self.ax is None:
            self.create_figure()
        else:
            self.ax.clear()
        
        # Get current points
        points = data.current_points
        
        if len(points) == 0:
            self.ax.text(0.5, 0.5, 'No data points', 
                        ha='center', va='center', transform=self.ax.transAxes)
            return self.fig, self.ax
        
        # Plot scatter
        self.ax.scatter(points[:, 0], points[:, 1], 
                       c=color, alpha=alpha, s=size, edgecolors='white', linewidth=0.5)
        
        # Set labels and title
        self.ax.set_xlabel('X', fontsize=12)
        self.ax.set_ylabel('Y', fontsize=12)
        self.ax.set_title(title, fontsize=14, fontweight='bold')
        
        # Set limits
        if xlim is not None:
            self.ax.set_xlim(xlim)
        if ylim is not None:
            self.ax.set_ylim(ylim)
        
        # Add grid
        self.ax.grid(True, alpha=0.3, linestyle='--')
        
        # Add statistics text if requested
        if show_stats:
            stats = data.get_stats(use_current=True)
            self._add_stats_text(stats)
        
        # Make layout tight
        self.fig.tight_layout()
        
        return self.fig, self.ax
    
    def plot_comparison(self,
                       data_before: ScatterplotData,
                       data_after: ScatterplotData,
                       errors: Optional[Dict] = None,
                       title_before: str = "Before",
                       title_after: str = "After",
                       use_same_bounds: bool = True) -> Figure:
        """
        Plot before/after comparison in side-by-side subplots.
        
        Args:
            data_before: Original dataset
            data_after: Transformed dataset
            errors: Optional error metrics to display
            title_before: Title for left subplot
            title_after: Title for right subplot
            use_same_bounds: Whether to use same axis limits for both plots
            
        Returns:
            Figure object
        """
        # Create new figure with 2 subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(self.figsize[0]*1.8, self.figsize[1]), 
                                       dpi=self.dpi)
        
        # Determine common bounds if requested
        if use_same_bounds:
            bounds_before = data_before.get_bounds(use_current=True)
            bounds_after = data_after.get_bounds(use_current=True)
            
            xlim = (min(bounds_before[0], bounds_after[0]),
                   max(bounds_before[1], bounds_after[1]))
            ylim = (min(bounds_before[2], bounds_after[2]),
                   max(bounds_before[3], bounds_after[3]))
        else:
            xlim, ylim = None, None
        
        # Plot before (left)
        self._plot_single_subplot(ax1, data_before, title_before, 
                                 color='steelblue', xlim=xlim, ylim=ylim)
        
        # Plot after (right)
        self._plot_single_subplot(ax2, data_after, title_after,
                                 color='coral', xlim=xlim, ylim=ylim)
        
        # Add error summary if provided
        if errors is not None:
            self._add_error_text(fig, errors)
        
        fig.tight_layout()
        return fig
    
    def _plot_single_subplot(self, ax: Axes, data: ScatterplotData, 
                            title: str, color: str,
                            xlim: Optional[Tuple[float, float]] = None,
                            ylim: Optional[Tuple[float, float]] = None):
        """Helper to plot a single subplot."""
        points = data.current_points
        
        if len(points) > 0:
            ax.scatter(points[:, 0], points[:, 1], 
                      c=color, alpha=0.6, s=50, edgecolors='white', linewidth=0.5)
        
        ax.set_xlabel('X', fontsize=11)
        ax.set_ylabel('Y', fontsize=11)
        ax.set_title(title, fontsize=13, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        if xlim is not None:
            ax.set_xlim(xlim)
        if ylim is not None:
            ax.set_ylim(ylim)
        
        # Add stats
        stats = data.get_stats(use_current=True)
        stats_text = self._format_stats_text(stats, compact=True)
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
               verticalalignment='top', fontsize=9,
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    def _add_stats_text(self, stats: Dict, position: str = 'upper left'):
        """Add statistics text box to current axes."""
        stats_text = self._format_stats_text(stats)
        
        # Determine position
        if position == 'upper left':
            x, y, va = 0.02, 0.98, 'top'
        elif position == 'upper right':
            x, y, va = 0.98, 0.98, 'top'
        else:
            x, y, va = 0.02, 0.98, 'top'
        
        self.ax.text(x, y, stats_text, transform=self.ax.transAxes,
                    verticalalignment=va, fontsize=10,
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    def _format_stats_text(self, stats: Dict, compact: bool = False) -> str:
        """Format statistics as text string."""
        if compact:
            return (f"N = {stats['n_points']}\n"
                   f"μₓ = {stats['mean_x']:.2f}, μᵧ = {stats['mean_y']:.2f}\n"
                   f"σₓ = {stats['std_x']:.2f}, σᵧ = {stats['std_y']:.2f}\n"
                   f"r = {stats['correlation']:.3f}")
        else:
            return (f"Statistics:\n"
                   f"N = {stats['n_points']}\n"
                   f"Mean X = {stats['mean_x']:.3f}\n"
                   f"Mean Y = {stats['mean_y']:.3f}\n"
                   f"Std X = {stats['std_x']:.3f}\n"
                   f"Std Y = {stats['std_y']:.3f}\n"
                   f"Correlation = {stats['correlation']:.3f}")
    
    def _add_error_text(self, fig: Figure, errors: Dict):
        """Add error summary text to figure."""
        error_text = (f"Errors:\n"
                     f"Δμₓ = {errors['error_mean_x']:.3f}  "
                     f"Δμᵧ = {errors['error_mean_y']:.3f}\n"
                     f"Δσₓ = {errors['error_std_x']:.3f}  "
                     f"Δσᵧ = {errors['error_std_y']:.3f}\n"
                     f"Δr = {errors['error_correlation']:.3f}\n"
                     f"Normalized Error = {errors['normalized_error']:.4f}")
        
        fig.text(0.5, 0.02, error_text, ha='center', fontsize=10,
                bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.9))
    
    def save_frame(self, filepath: str, fig: Optional[Figure] = None):
        """
        Save current or specified figure to file.
        
        Args:
            filepath: Path where to save the figure
            fig: Optional figure to save (uses self.fig if not provided)
        """
        if fig is None:
            if self.fig is None:
                raise ValueError("No figure to save. Create a plot first.")
            fig = self.fig
        
        # Create directory if needed
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        # Save with tight bounding box
        fig.savefig(filepath, dpi=self.dpi, bbox_inches='tight')
        print(f"Saved figure to: {filepath}")
    
    def show(self):
        """Display the current figure."""
        if self.fig is not None:
            plt.show()
        else:
            print("No figure to show. Create a plot first.")
    
    def close(self):
        """Close the current figure and free memory."""
        if self.fig is not None:
            plt.close(self.fig)
            self.fig = None
            self.ax = None
    
    # ========================================================================
    # PERSISTENCE DIAGRAM VISUALIZATION (Phase 2)
    # ========================================================================
    
    @staticmethod
    def plot_persistence_diagram(ax: Axes, 
                                 dgm: np.ndarray,
                                 title: str = "Persistence Diagram",
                                 color: str = 'blue',
                                 alpha: float = 0.6,
                                 size: float = 50) -> Axes:
        """
        Plot a single persistence diagram on the given axes.
        
        Args:
            ax: Matplotlib axes to plot on
            dgm: Nx2 array of [birth, death] pairs
            title: Plot title
            color: Point color
            alpha: Point transparency
            size: Point size
            
        Returns:
            Modified axes
        """
        if len(dgm) == 0:
            ax.text(0.5, 0.5, 'No features', 
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_title(title, fontweight='bold')
            return ax
        
        # Remove infinite death times for plotting
        dgm_finite = dgm[np.isfinite(dgm).all(axis=1)]
        dgm_inf = dgm[~np.isfinite(dgm).all(axis=1)]
        
        # Plot finite points
        if len(dgm_finite) > 0:
            ax.scatter(dgm_finite[:, 0], dgm_finite[:, 1], 
                      c=color, alpha=alpha, s=size, 
                      edgecolors='white', linewidth=0.5,
                      label='Finite')
        
        # Plot diagonal line (birth = death)
        if len(dgm_finite) > 0:
            max_val = max(dgm_finite[:, 1].max(), dgm_finite[:, 0].max())
            min_val = min(dgm_finite[:, 1].min(), dgm_finite[:, 0].min())
            ax.plot([min_val, max_val], [min_val, max_val], 
                   'k--', alpha=0.3, linewidth=1, label='Birth=Death')
            ax.set_xlim(min_val - 0.1 * (max_val - min_val), 
                       max_val + 0.1 * (max_val - min_val))
            ax.set_ylim(min_val - 0.1 * (max_val - min_val), 
                       max_val + 0.1 * (max_val - min_val))
        
        # Indicate infinite points
        if len(dgm_inf) > 0:
            # Plot with a special marker at the top
            y_top = ax.get_ylim()[1] if len(dgm_finite) > 0 else 1.0
            ax.scatter(dgm_inf[:, 0], [y_top] * len(dgm_inf),
                      c=color, alpha=alpha, s=size, marker='^',
                      edgecolors='red', linewidth=2,
                      label=f'Infinite ({len(dgm_inf)})')
        
        ax.set_xlabel('Birth', fontsize=10)
        ax.set_ylabel('Death', fontsize=10)
        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_aspect('equal')
        
        if len(dgm_inf) > 0:
            ax.legend(fontsize=8, loc='upper left')
        
        return ax
    
    def plot_persistence_diagrams(self,
                                  dgm_dict: Dict[str, np.ndarray],
                                  title_prefix: str = "") -> Figure:
        """
        Plot multiple persistence diagrams (H0, H1, etc.) in a grid.
        
        Args:
            dgm_dict: Dictionary with keys like 'H0', 'H1' and diagram arrays as values
            title_prefix: Prefix for subplot titles (e.g., "Original" or "Modified")
            
        Returns:
            Figure object
        """
        n_diagrams = len(dgm_dict)
        if n_diagrams == 0:
            fig, ax = plt.subplots(figsize=self.figsize, dpi=self.dpi)
            ax.text(0.5, 0.5, 'No diagrams', ha='center', va='center')
            return fig
        
        # Create subplots (1 row if <= 2 diagrams, else 2 columns)
        if n_diagrams <= 2:
            fig, axes = plt.subplots(1, n_diagrams, 
                                     figsize=(self.figsize[0] * n_diagrams/2, self.figsize[1]/2),
                                     dpi=self.dpi)
            if n_diagrams == 1:
                axes = [axes]
        else:
            ncols = 2
            nrows = (n_diagrams + 1) // 2
            fig, axes = plt.subplots(nrows, ncols, 
                                     figsize=(self.figsize[0], self.figsize[1] * nrows / 2),
                                     dpi=self.dpi)
            axes = axes.flatten()
        
        # Plot each diagram
        colors = ['steelblue', 'coral', 'green', 'purple']
        for i, (key, dgm) in enumerate(dgm_dict.items()):
            if i < len(axes):
                title = f"{title_prefix} {key}" if title_prefix else key
                color = colors[i % len(colors)]
                self.plot_persistence_diagram(axes[i], dgm, title=title, color=color)
        
        # Hide unused axes
        for i in range(len(dgm_dict), len(axes)):
            axes[i].axis('off')
        
        fig.tight_layout()
        return fig
    
    def plot_scatterplot_with_persistence(self,
                                          data: ScatterplotData,
                                          dgm_dict: Dict[str, np.ndarray],
                                          title: str = "Dataset Analysis") -> Figure:
        """
        Plot scatterplot alongside persistence diagrams.
        
        Creates a figure with the scatterplot on the left and persistence
        diagrams (H0, H1) on the right.
        
        Args:
            data: ScatterplotData to visualize
            dgm_dict: Dictionary of persistence diagrams
            title: Overall figure title
            
        Returns:
            Figure object
        """
        # Create figure with 1 row, 3 columns (scatter, H0, H1)
        fig, axes = plt.subplots(1, 3, figsize=(15, 5), dpi=self.dpi)
        
        # Plot scatterplot
        points = data.current_points
        if len(points) > 0:
            axes[0].scatter(points[:, 0], points[:, 1],
                          c='steelblue', alpha=0.6, s=50,
                          edgecolors='white', linewidth=0.5)
            bounds = data.get_bounds()
            axes[0].set_xlim(bounds[0], bounds[1])
            axes[0].set_ylim(bounds[2], bounds[3])
        
        axes[0].set_xlabel('X', fontsize=11)
        axes[0].set_ylabel('Y', fontsize=11)
        axes[0].set_title('Scatterplot', fontsize=12, fontweight='bold')
        axes[0].grid(True, alpha=0.3, linestyle='--')
        
        # Add stats
        stats = data.get_stats()
        stats_text = self._format_stats_text(stats, compact=True)
        axes[0].text(0.02, 0.98, stats_text, transform=axes[0].transAxes,
                    verticalalignment='top', fontsize=9,
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # Plot persistence diagrams
        colors = ['coral', 'green']
        for i, (key, dgm) in enumerate(dgm_dict.items()):
            if i < 2:  # Only plot H0 and H1
                self.plot_persistence_diagram(axes[i+1], dgm, 
                                             title=f"{key}", 
                                             color=colors[i])
        
        fig.suptitle(title, fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        return fig
    
    def plot_comparison_with_persistence(self,
                                        data_before: ScatterplotData,
                                        data_after: ScatterplotData,
                                        errors: Dict,
                                        title_before: str = "Before",
                                        title_after: str = "After") -> Figure:
        """
        Plot comprehensive before/after comparison with persistence diagrams.
        
        Creates a 4-panel layout:
        - Top left: Before scatterplot
        - Top right: After scatterplot
        - Bottom left: Before persistence diagrams (H0, H1)
        - Bottom right: After persistence diagrams (H0, H1)
        
        Args:
            data_before: Original dataset
            data_after: Transformed dataset
            errors: Error metrics from compare_datasets_with_topology()
            title_before: Title for before plots
            title_after: Title for after plots
            
        Returns:
            Figure object
        """
        # Create 2x4 grid: [scatter, scatter] on top, [H0, H1, H0, H1] on bottom
        fig = plt.figure(figsize=(16, 10), dpi=self.dpi)
        gs = fig.add_gridspec(2, 4, hspace=0.3, wspace=0.3)
        
        # Top row: scatterplots
        ax_before = fig.add_subplot(gs[0, 0:2])
        ax_after = fig.add_subplot(gs[0, 2:4])
        
        # Bottom row: persistence diagrams
        ax_h0_before = fig.add_subplot(gs[1, 0])
        ax_h1_before = fig.add_subplot(gs[1, 1])
        ax_h0_after = fig.add_subplot(gs[1, 2])
        ax_h1_after = fig.add_subplot(gs[1, 3])
        
        # Get common bounds for scatterplots
        bounds_before = data_before.get_bounds()
        bounds_after = data_after.get_bounds()
        xlim = (min(bounds_before[0], bounds_after[0]),
               max(bounds_before[1], bounds_after[1]))
        ylim = (min(bounds_before[2], bounds_after[2]),
               max(bounds_before[3], bounds_after[3]))
        
        # Plot before scatterplot
        self._plot_single_subplot(ax_before, data_before, title_before,
                                 color='steelblue', xlim=xlim, ylim=ylim)
        
        # Plot after scatterplot
        self._plot_single_subplot(ax_after, data_after, title_after,
                                 color='coral', xlim=xlim, ylim=ylim)
        
        # Plot persistence diagrams
        if 'dgm1' in errors and 'dgm2' in errors:
            dgm_before = errors['dgm1']
            dgm_after = errors['dgm2']
            
            # Before PDs
            if 'H0' in dgm_before:
                self.plot_persistence_diagram(ax_h0_before, dgm_before['H0'],
                                             title=f"{title_before} H0",
                                             color='steelblue')
            if 'H1' in dgm_before:
                self.plot_persistence_diagram(ax_h1_before, dgm_before['H1'],
                                             title=f"{title_before} H1",
                                             color='steelblue')
            
            # After PDs
            if 'H0' in dgm_after:
                self.plot_persistence_diagram(ax_h0_after, dgm_after['H0'],
                                             title=f"{title_after} H0",
                                             color='coral')
            if 'H1' in dgm_after:
                self.plot_persistence_diagram(ax_h1_after, dgm_after['H1'],
                                             title=f"{title_after} H1",
                                             color='coral')
        
        # Add error summary at the bottom
        self._add_complete_error_text(fig, errors)
        
        return fig
    
    def _add_complete_error_text(self, fig: Figure, errors: Dict):
        """Add comprehensive error summary (statistical + topological) to figure."""
        error_lines = []
        
        # Statistical errors
        if 'error_mean_x' in errors:
            error_lines.append(
                f"Statistical: Δμ=({errors['error_mean_x']:.3f}, {errors['error_mean_y']:.3f}) "
                f"Δσ=({errors['error_std_x']:.3f}, {errors['error_std_y']:.3f}) "
                f"Δr={errors['error_correlation']:.3f}"
            )
        
        # Topological errors
        if 'bottleneck_H0' in errors or 'bottleneck_H1' in errors:
            topo_parts = []
            if 'bottleneck_H0' in errors:
                topo_parts.append(f"H0_bn={errors['bottleneck_H0']:.3f}")
            if 'bottleneck_H1' in errors:
                topo_parts.append(f"H1_bn={errors['bottleneck_H1']:.3f}")
            if 'wasserstein_H0' in errors:
                topo_parts.append(f"H0_ws={errors['wasserstein_H0']:.3f}")
            if 'wasserstein_H1' in errors:
                topo_parts.append(f"H1_ws={errors['wasserstein_H1']:.3f}")
            error_lines.append(f"Topological: {' '.join(topo_parts)}")
        
        # Combined scores
        score_parts = []
        if 'normalized_error' in errors:
            score_parts.append(f"Stat={errors['normalized_error']:.4f}")
        if 'topological_error' in errors:
            score_parts.append(f"Topo={errors['topological_error']:.4f}")
        if 'combined_error' in errors:
            score_parts.append(f"Combined={errors['combined_error']:.4f}")
        
        if score_parts:
            error_lines.append(f"Scores: {' '.join(score_parts)}")
        
        error_text = "\n".join(error_lines)
        
        fig.text(0.5, 0.01, error_text, ha='center', fontsize=9,
                bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.9))
    
    def _format_stats_text(self, stats: Dict, compact: bool = False) -> str:
        """Format statistics as text string."""
        if compact:
            return (f"N = {stats['n_points']}\n"
                   f"μₓ = {stats['mean_x']:.2f}, μᵧ = {stats['mean_y']:.2f}\n"
                   f"σₓ = {stats['std_x']:.2f}, σᵧ = {stats['std_y']:.2f}\n"
                   f"r = {stats['correlation']:.3f}")
        else:
            return (f"Statistics:\n"
                   f"N = {stats['n_points']}\n"
                   f"Mean X = {stats['mean_x']:.3f}\n"
                   f"Mean Y = {stats['mean_y']:.3f}\n"
                   f"Std X = {stats['std_x']:.3f}\n"
                   f"Std Y = {stats['std_y']:.3f}\n"
                   f"Correlation = {stats['correlation']:.3f}")
    
    # ========================================================================
    # DENSITY VISUALIZATION (Phase 3)
    # ========================================================================
    
    @staticmethod
    def plot_density_heatmap(ax: Axes,
                            density_grid: np.ndarray,
                            grid_info: Dict,
                            title: str = "Density Distribution",
                            cmap: str = 'hot',
                            show_colorbar: bool = True) -> Axes:
        """
        Plot density distribution as a heatmap.
        
        Args:
            ax: Matplotlib axes to plot on
            density_grid: 2D array of densities (rows x cols)
            grid_info: Dictionary with bounds and bin edges
            title: Plot title
            cmap: Colormap name
            show_colorbar: Whether to show colorbar
            
        Returns:
            Modified axes
        """
        bounds = grid_info['bounds']
        x_min, x_max, y_min, y_max = bounds
        
        # Plot heatmap
        im = ax.imshow(
            density_grid,
            extent=[x_min, x_max, y_min, y_max],
            origin='lower',
            cmap=cmap,
            aspect='auto',
            interpolation='nearest'
        )
        
        if show_colorbar:
            plt.colorbar(im, ax=ax, label='Density')
        
        ax.set_xlabel('X', fontsize=10)
        ax.set_ylabel('Y', fontsize=10)
        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.grid(True, alpha=0.2, color='white', linestyle='--')
        
        return ax
    
    def plot_scatterplot_with_density(self,
                                      data: ScatterplotData,
                                      density_grid: np.ndarray,
                                      grid_info: Dict,
                                      title: str = "Dataset with Density") -> Figure:
        """
        Plot scatterplot alongside density heatmap.
        
        Args:
            data: ScatterplotData to visualize
            density_grid: Density grid from ErrorMetrics.compute_density_grid()
            grid_info: Grid information
            title: Overall figure title
            
        Returns:
            Figure object
        """
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=self.dpi)
        
        # Plot scatterplot
        points = data.current_points
        bounds = grid_info['bounds']
        
        if len(points) > 0:
            axes[0].scatter(points[:, 0], points[:, 1],
                          c='steelblue', alpha=0.6, s=50,
                          edgecolors='white', linewidth=0.5)
            axes[0].set_xlim(bounds[0], bounds[1])
            axes[0].set_ylim(bounds[2], bounds[3])
        
        axes[0].set_xlabel('X', fontsize=11)
        axes[0].set_ylabel('Y', fontsize=11)
        axes[0].set_title('Scatterplot', fontsize=12, fontweight='bold')
        axes[0].grid(True, alpha=0.3, linestyle='--')
        
        # Add stats
        stats = data.get_stats()
        stats_text = self._format_stats_text(stats, compact=True)
        axes[0].text(0.02, 0.98, stats_text, transform=axes[0].transAxes,
                    verticalalignment='top', fontsize=9,
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # Plot density heatmap
        self.plot_density_heatmap(axes[1], density_grid, grid_info,
                                 title="Density Heatmap")
        
        fig.suptitle(title, fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        return fig
    
    def plot_complete_comparison(self,
                                data_before: ScatterplotData,
                                data_after: ScatterplotData,
                                errors: Dict,
                                title_before: str = "Before",
                                title_after: str = "After") -> Figure:
        """
        Complete comparison with scatterplots, persistence diagrams, AND density.
        
        Creates a comprehensive 3x4 layout:
        - Row 1: Before/after scatterplots + densities
        - Row 2: Before/after persistence diagrams (H0, H1)
        - Row 3: Density difference heatmap + summary
        
        Args:
            data_before: Original dataset
            data_after: Transformed dataset
            errors: Error metrics from compare_datasets_complete()
            title_before: Title for before plots
            title_after: Title for after plots
            
        Returns:
            Figure object
        """
        # Create 3x4 grid
        fig = plt.figure(figsize=(18, 14), dpi=self.dpi)
        gs = fig.add_gridspec(3, 4, hspace=0.35, wspace=0.35)
        
        # ===== ROW 1: Scatterplots and Densities =====
        ax_scatter_before = fig.add_subplot(gs[0, 0:2])
        ax_scatter_after = fig.add_subplot(gs[0, 2:4])
        
        # Get common bounds
        if 'grid_info' in errors:
            bounds = errors['grid_info']['bounds']
        else:
            bounds_before = data_before.get_bounds()
            bounds_after = data_after.get_bounds()
            bounds = (
                min(bounds_before[0], bounds_after[0]),
                max(bounds_before[1], bounds_after[1]),
                min(bounds_before[2], bounds_after[2]),
                max(bounds_before[3], bounds_after[3])
            )
        
        xlim = (bounds[0], bounds[1])
        ylim = (bounds[2], bounds[3])
        
        # Plot scatterplots
        self._plot_single_subplot(ax_scatter_before, data_before, title_before,
                                 color='steelblue', xlim=xlim, ylim=ylim)
        self._plot_single_subplot(ax_scatter_after, data_after, title_after,
                                 color='coral', xlim=xlim, ylim=ylim)
        
        # ===== ROW 2: Persistence Diagrams =====
        ax_h0_before = fig.add_subplot(gs[1, 0])
        ax_h1_before = fig.add_subplot(gs[1, 1])
        ax_h0_after = fig.add_subplot(gs[1, 2])
        ax_h1_after = fig.add_subplot(gs[1, 3])
        
        if 'dgm1' in errors and 'dgm2' in errors:
            dgm_before = errors['dgm1']
            dgm_after = errors['dgm2']
            
            # Before PDs
            if 'H0' in dgm_before:
                self.plot_persistence_diagram(ax_h0_before, dgm_before['H0'],
                                             title=f"{title_before} H0",
                                             color='steelblue')
            if 'H1' in dgm_before:
                self.plot_persistence_diagram(ax_h1_before, dgm_before['H1'],
                                             title=f"{title_before} H1",
                                             color='steelblue')
            
            # After PDs
            if 'H0' in dgm_after:
                self.plot_persistence_diagram(ax_h0_after, dgm_after['H0'],
                                             title=f"{title_after} H0",
                                             color='coral')
            if 'H1' in dgm_after:
                self.plot_persistence_diagram(ax_h1_after, dgm_after['H1'],
                                             title=f"{title_after} H1",
                                             color='coral')
        
        # ===== ROW 3: Density Heatmaps =====
        ax_density_before = fig.add_subplot(gs[2, 0])
        ax_density_after = fig.add_subplot(gs[2, 1])
        ax_density_diff = fig.add_subplot(gs[2, 2])
        ax_summary = fig.add_subplot(gs[2, 3])
        
        if 'density1' in errors and 'density2' in errors:
            density_before = errors['density1']
            density_after = errors['density2']
            grid_info = errors['grid_info']
            
            # Plot density heatmaps
            self.plot_density_heatmap(ax_density_before, density_before, grid_info,
                                     title=f"{title_before} Density",
                                     show_colorbar=False)
            self.plot_density_heatmap(ax_density_after, density_after, grid_info,
                                     title=f"{title_after} Density",
                                     show_colorbar=False)
            
            # Plot density difference
            density_diff = np.abs(density_before - density_after)
            self.plot_density_heatmap(ax_density_diff, density_diff, grid_info,
                                     title="Density Difference (|Δ|)",
                                     cmap='Reds', show_colorbar=False)
            
            # Summary text in last panel
            ax_summary.axis('off')
            summary_text = self._format_complete_error_summary(errors)
            ax_summary.text(0.1, 0.5, summary_text,
                          transform=ax_summary.transAxes,
                          fontsize=9, verticalalignment='center',
                          fontfamily='monospace',
                          bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
        
        fig.suptitle(f"Complete Analysis: {title_before} vs {title_after}",
                    fontsize=16, fontweight='bold')
        
        return fig
    
    def _format_complete_error_summary(self, errors: Dict) -> str:
        """Format complete error summary for text display."""
        lines = []
        
        # Statistical
        if 'normalized_error' in errors:
            lines.append("STATISTICAL")
            lines.append(f"  Score: {errors['normalized_error']:.4f}")
            if 'error_correlation' in errors:
                lines.append(f"  Δr: {errors['error_correlation']:.4f}")
        
        # Topological
        if 'topological_error' in errors:
            lines.append("\nTOPOLOGICAL")
            lines.append(f"  Score: {errors['topological_error']:.4f}")
            if 'bottleneck_H1' in errors:
                lines.append(f"  H1_bn: {errors['bottleneck_H1']:.4f}")
        
        # Density
        if 'density_error' in errors:
            lines.append("\nDENSITY")
            lines.append(f"  Score: {errors['density_error']:.4f}")
            if 'density_js_distance' in errors:
                lines.append(f"  JS: {errors['density_js_distance']:.4f}")
        
        # Combined
        if 'combined_error_all' in errors:
            lines.append("\n" + "="*25)
            lines.append(f"COMBINED: {errors['combined_error_all']:.4f}")
        
        return "\n".join(lines)
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - clean up figure."""
        self.close()
