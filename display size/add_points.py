"""
Point Addition Strategy: Add points to original dataset.

Starting from the original dataset (100%), add points to reach 125% of original size.
Maintains 16:9 aspect ratio throughout the addition process.
Display size grows proportionally from 8.0" × 4.5" to 10.0" × 5.625".

Addition Strategy:
1. kNN Centroid: Randomly select a point from the current set, find its k-nearest neighbors,
   compute the centroid of those neighbors, and place the new point at that location.

Note: This is completely independent of the FPS reduction strategy.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
from sklearn.neighbors import NearestNeighbors
import sys


class PointAdder:
    """Add points back to reduced dataset using kNN centroid strategy."""
    
    def __init__(self, dataset_name, data_dir="data", base_output_dir="Result", k_neighbors=5):
        """
        Initialize point adder.
        
        Args:
            dataset_name: Name of dataset (e.g., 'dino')
            data_dir: Directory containing original CSV datasets
            base_output_dir: Base directory for output
            k_neighbors: Number of nearest neighbors to use for centroid calculation
        """
        self.dataset_name = dataset_name
        self.data_dir = Path(data_dir)
        self.base_output_dir = Path(base_output_dir)
        self.k_neighbors = k_neighbors
        
        # Display size parameters (16:9 aspect ratio)
        self.scatter_aspect_ratio = 16.0 / 9.0
        self.scatter_initial_size = 8.0  # inches (width) - starting size
        self.scatter_initial_height = self.scatter_initial_size / self.scatter_aspect_ratio
        self.scatter_target_ratio = 1.25  # Add to 125% of original size
        self.scatter_target_size = self.scatter_initial_size * self.scatter_target_ratio
        self.scatter_target_height = self.scatter_target_size / self.scatter_aspect_ratio
        
        # Panel size for PD and stats
        self.panel_size = 4.0
        
        # Output directory for addition results
        self.output_dir = self.base_output_dir / "POINT_ADDITION" / dataset_name
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def load_data(self, csv_path):
        """Load point data from CSV file."""
        df = pd.read_csv(csv_path)
        return df[['x', 'y']].values
    
    def add_point_knn_centroid(self, points):
        """
        Add a new point using kNN centroid strategy.
        
        Strategy:
        1. Randomly select a point from the current set
        2. Find its k nearest neighbors
        3. Compute the centroid of those neighbors
        4. Place the new point at that centroid location
        
        Args:
            points: Current point set (n, 2)
            
        Returns:
            New point set with one additional point (n+1, 2)
        """
        n_points = len(points)
        
        # Randomly select a point
        selected_idx = np.random.randint(0, n_points)
        selected_point = points[selected_idx]
        
        # Find k nearest neighbors (k+1 because the point itself will be included)
        k = min(self.k_neighbors + 1, n_points)
        nbrs = NearestNeighbors(n_neighbors=k, algorithm='ball_tree').fit(points)
        distances, indices = nbrs.kneighbors([selected_point])
        
        # Get the neighbors (excluding the selected point itself)
        neighbor_indices = indices[0][1:]  # Skip first one (itself)
        neighbors = points[neighbor_indices]
        
        # Compute centroid
        new_point = np.mean(neighbors, axis=0)
        
        # Add new point to the dataset
        new_points = np.vstack([points, new_point])
        
        return new_points
    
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
        
        # Topological error (simple: difference in H1 feature count)
        topo_error = 0.0
        if original_pd is not None and current_pd is not None:
            orig_h1 = len(original_pd[1]) if len(original_pd) > 1 else 0
            curr_h1 = len(current_pd[1]) if len(current_pd) > 1 else 0
            topo_error = abs(orig_h1 - curr_h1)
        
        return {
            'statistical': stat_error,
            'topological': topo_error
        }
    
    def add_points(self, original_csv=None):
        """
        Add points to original dataset to reach 125% of original size.
        
        Args:
            original_csv: Path to original dataset CSV (starting point)
        """
        # Load data
        if original_csv is None:
            original_csv = self.data_dir / f"{self.dataset_name}.csv"
        
        if not original_csv.exists():
            print(f"Error: Original CSV not found: {original_csv}")
            return
        
        original_points = self.load_data(original_csv)
        current_points = original_points.copy()  # Start with original dataset
        
        n_original = len(original_points)
        n_start = n_original  # Start with original
        n_target = int(n_original * self.scatter_target_ratio)
        n_to_add = n_target - n_start
        
        print("=" * 70)
        print(f"  POINT ADDITION: {self.dataset_name.upper()}")
        print("=" * 70)
        print(f"Starting points: {n_start} (100% - original dataset)")
        print(f"Target points: {n_target} (125% of original)")
        print(f"Points to add: {n_to_add}")
        print(f"Strategy: kNN Centroid (k={self.k_neighbors})")
        print(f"Display size: {self.scatter_initial_size:.1f}\" x {self.scatter_initial_height:.2f}\" -> "
              f"{self.scatter_target_size:.1f}\" x {self.scatter_target_height:.2f}\"")
        print("=" * 70)
        print()
        
        # Compute reference statistics
        original_stats = self.compute_statistics(original_points)
        original_pd = self.compute_persistence(original_points)
        
        # Add points iteratively
        for i in range(n_to_add):
            current_points = self.add_point_knn_centroid(current_points)
            
            # Save every frame
            frame_num = i
            csv_path = self.output_dir / f"frame_{frame_num:03d}.csv"
            df = pd.DataFrame(current_points, columns=['x', 'y'])
            df.to_csv(csv_path, index=False)
            
            # Compute statistics and errors
            current_stats = self.compute_statistics(current_points)
            current_pd = self.compute_persistence(current_points)
            errors = self.compute_errors(original_stats, current_stats, original_pd, current_pd)
            
            # Print progress
            print(f"Frame {frame_num}/{n_to_add-1}: {len(current_points)} points "
                  f"({100*len(current_points)/n_original:.1f}% of original), "
                  f"Stat Err: {errors['statistical']:.6f}, "
                  f"Topo Err: {errors['topological']:.1f}")
            
            # Create visualization for this frame
            self._create_visualization(
                original_points, current_points, 
                original_stats, current_stats,
                original_pd, current_pd,
                errors, frame_num, n_to_add
            )
        
        print(f"\nCompleted! Added {n_to_add} points.")
        print(f"Final: {len(current_points)} points ({100*len(current_points)/n_original:.1f}% of original)")
        print(f"Results saved to: {self.output_dir}")
    
    def _get_last_frame_number(self):
        """Get the last frame number from FPS results."""
        csv_files = list(self.fps_dir.glob("frame_*.csv"))
        if not csv_files:
            return 0
        frame_numbers = [int(f.stem.split('_')[1]) for f in csv_files]
        return max(frame_numbers)
    
    def _create_visualization(self, original_points, current_points, 
                            original_stats, current_stats,
                            original_pd, current_pd,
                            errors, frame_num, total_frames):
        """Create visualization for current frame."""
        # Calculate display sizes (grows from initial to target)
        progress = frame_num / (total_frames - 1) if total_frames > 1 else 0
        scatter_size = self.scatter_initial_size + (self.scatter_target_size - self.scatter_initial_size) * progress
        scatter_height = scatter_size / self.scatter_aspect_ratio
        
        # Calculate point size (grows as display grows)
        point_size = 20 * ((scatter_size / self.scatter_initial_size) ** 2)
        
        # Create figure
        total_width = scatter_size + self.panel_size * 2
        total_height = max(scatter_height, self.panel_size)
        
        fig = plt.figure(figsize=(total_width, total_height))
        gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.3,
                     width_ratios=[scatter_size, self.panel_size, self.panel_size],
                     height_ratios=[1, 1])
        
        # Scatterplot
        ax_scatter = fig.add_subplot(gs[:, 0])
        ax_scatter.scatter(current_points[:, 0], current_points[:, 1], 
                          s=point_size, alpha=0.7, color='blue')
        ax_scatter.set_aspect('equal')
        ax_scatter.set_title(f'Adding Points (Frame {frame_num}/{total_frames})\n'
                           f'{len(current_points)} points, {scatter_size:.2f}" × {scatter_height:.2f}"',
                           fontsize=10, fontweight='bold')
        ax_scatter.set_xlabel('X')
        ax_scatter.set_ylabel('Y')
        ax_scatter.grid(True, alpha=0.3)
        
        # Persistence Diagram
        ax_pd = fig.add_subplot(gs[:, 1])
        if current_pd is not None:
            plot_diagrams(current_pd, ax=ax_pd, legend=False)
        ax_pd.set_title('Persistence Diagram', fontsize=10, fontweight='bold')
        ax_pd.set_aspect('equal')
        ax_pd.grid(True, alpha=0.3)
        
        # Statistics and Errors Panel
        ax_info = fig.add_subplot(gs[:, 2])
        ax_info.set_xlim(0, 1)
        ax_info.set_ylim(0, 1)
        ax_info.axis('off')
        
        info_text = f"═══ STATISTICS ═══\n\n"
        info_text += f"Points: {len(current_points)} / {len(original_points)}\n"
        info_text += f"  ({100*len(current_points)/len(original_points):.1f}% of original)\n\n"
        info_text += f"Mean X: {current_stats['mean_x']:.2f}\n"
        info_text += f"Mean Y: {current_stats['mean_y']:.2f}\n"
        info_text += f"Std X: {current_stats['std_x']:.2f}\n"
        info_text += f"Std Y: {current_stats['std_y']:.2f}\n"
        info_text += f"Corr: {current_stats['correlation']:.4f}\n\n"
        info_text += f"═══ ERRORS ═══\n\n"
        info_text += f"Statistical: {errors['statistical']:.6f}\n"
        info_text += f"Topological: {errors['topological']:.1f}\n\n"
        info_text += f"Δ Mean X: {current_stats['mean_x'] - original_stats['mean_x']:+.4f}\n"
        info_text += f"Δ Mean Y: {current_stats['mean_y'] - original_stats['mean_y']:+.4f}\n"
        info_text += f"Δ Std X: {current_stats['std_x'] - original_stats['std_x']:+.4f}\n"
        info_text += f"Δ Std Y: {current_stats['std_y'] - original_stats['std_y']:+.4f}\n"
        info_text += f"Δ Corr: {current_stats['correlation'] - original_stats['correlation']:+.6f}"
        
        ax_info.text(0.05, 0.98, info_text, fontsize=7.5, family='monospace',
                    verticalalignment='top', transform=ax_info.transAxes,
                    bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.3))
        
        plt.suptitle(f'Point Addition: {self.dataset_name.upper()} (kNN Centroid)',
                    fontsize=12, fontweight='bold')
        
        # Save
        png_path = self.output_dir / f"frame_{frame_num:03d}.png"
        plt.savefig(png_path, dpi=150, bbox_inches='tight')
        plt.close()


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python add_points.py <dataset_name> [k_neighbors]")
        print("Example: python add_points.py dino 5")
        print("\nNote: Reads original dataset from data/ directory")
        print("      Completely independent of FPS reduction strategy")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    k_neighbors = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    adder = PointAdder(dataset_name, data_dir="data", k_neighbors=k_neighbors)
    adder.add_points()


if __name__ == "__main__":
    main()
