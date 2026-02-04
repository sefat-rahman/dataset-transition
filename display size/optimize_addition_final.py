"""
Optimize the final frame from point addition using perturbation.

Applies minimal perturbation to the final frame (125% of original) to find:
1. Topology-optimized version (minimize topological error)
2. Statistical-optimized version (minimize statistical error)
3. Density-optimized version (balance both errors)

Similar to the reduction optimization but independent and with minimal perturbation strength.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams
from sklearn.neighbors import NearestNeighbors
from scipy.stats import gaussian_kde
import sys


class FinalFrameOptimizer:
    """Optimize final addition frame using minimal perturbation."""
    
    def __init__(self, dataset_name, data_dir="data", base_output_dir="Result", 
                 perturbation_strength=0.5, max_iterations=500):
        """
        Initialize optimizer.
        
        Args:
            dataset_name: Name of dataset
            data_dir: Directory containing original datasets
            base_output_dir: Base directory for results
            perturbation_strength: Strength of perturbation (very minimal for final frame)
            max_iterations: Maximum iterations for optimization
        """
        self.dataset_name = dataset_name
        self.data_dir = Path(data_dir)
        self.base_output_dir = Path(base_output_dir)
        self.perturbation_strength = perturbation_strength
        self.max_iterations = max_iterations
        
        # Directories
        self.addition_dir = self.base_output_dir / "POINT_ADDITION" / dataset_name
        self.output_dir = self.addition_dir  # Save optimized versions in same directory
        
        # Display size (final addition size: 125% = 10.0" × 5.625")
        self.scatter_aspect_ratio = 16.0 / 9.0
        self.scatter_size = 10.0  # Final addition size
        self.scatter_height = self.scatter_size / self.scatter_aspect_ratio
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
        
        return {
            'statistical': stat_error,
            'topological': topo_error
        }
    
    def compute_density_score(self, points):
        """Compute density-based score (for density optimization)."""
        try:
            if len(points) < 2:
                return 0.0
            kde = gaussian_kde(points.T)
            density = kde(points.T)
            return np.std(density)  # Higher std = more varied density
        except:
            return 0.0
    
    def perturb_point(self, point, points, original_bounds):
        """Apply minimal perturbation to a point."""
        # Very small perturbation
        noise = np.random.randn(2) * self.perturbation_strength
        new_point = point + noise
        
        # Keep within original bounds
        new_point[0] = np.clip(new_point[0], original_bounds[0][0], original_bounds[0][1])
        new_point[1] = np.clip(new_point[1], original_bounds[1][0], original_bounds[1][1])
        
        return new_point
    
    def optimize_topology(self, original_points, final_points):
        """Optimize for minimal topological error."""
        print("\n--- TOPOLOGY OPTIMIZATION ---")
        
        # Compute references
        original_stats = self.compute_statistics(original_points)
        original_pd = self.compute_persistence(original_points)
        
        # Get original bounds
        bounds = [
            (np.min(original_points[:, 0]), np.max(original_points[:, 0])),
            (np.min(original_points[:, 1]), np.max(original_points[:, 1]))
        ]
        
        best_points = final_points.copy()
        best_pd = self.compute_persistence(best_points)
        best_stats = self.compute_statistics(best_points)
        best_errors = self.compute_errors(original_stats, best_stats, original_pd, best_pd)
        best_topo_error = best_errors['topological']
        
        print(f"Initial - Topo Err: {best_topo_error:.1f}, Stat Err: {best_errors['statistical']:.6f}")
        
        for iteration in range(self.max_iterations):
            # Perturb random point
            candidate_points = best_points.copy()
            idx = np.random.randint(0, len(candidate_points))
            candidate_points[idx] = self.perturb_point(candidate_points[idx], candidate_points, bounds)
            
            # Evaluate
            candidate_pd = self.compute_persistence(candidate_points)
            candidate_stats = self.compute_statistics(candidate_points)
            candidate_errors = self.compute_errors(original_stats, candidate_stats, original_pd, candidate_pd)
            
            # Accept if topology improves (or same topology but better stats)
            if (candidate_errors['topological'] < best_topo_error or
                (candidate_errors['topological'] == best_topo_error and 
                 candidate_errors['statistical'] < best_errors['statistical'])):
                best_points = candidate_points
                best_errors = candidate_errors
                best_topo_error = candidate_errors['topological']
                
                if (iteration + 1) % 100 == 0:
                    print(f"Iter {iteration+1}: Topo Err: {best_topo_error:.1f}, Stat Err: {best_errors['statistical']:.6f}")
        
        print(f"Final - Topo Err: {best_topo_error:.1f}, Stat Err: {best_errors['statistical']:.6f}")
        return best_points
    
    def optimize_statistical(self, original_points, final_points):
        """Optimize for minimal statistical error."""
        print("\n--- STATISTICAL OPTIMIZATION ---")
        
        # Compute references
        original_stats = self.compute_statistics(original_points)
        original_pd = self.compute_persistence(original_points)
        
        # Get original bounds
        bounds = [
            (np.min(original_points[:, 0]), np.max(original_points[:, 0])),
            (np.min(original_points[:, 1]), np.max(original_points[:, 1]))
        ]
        
        best_points = final_points.copy()
        best_stats = self.compute_statistics(best_points)
        best_pd = self.compute_persistence(best_points)
        best_errors = self.compute_errors(original_stats, best_stats, original_pd, best_pd)
        best_stat_error = best_errors['statistical']
        
        print(f"Initial - Stat Err: {best_stat_error:.6f}, Topo Err: {best_errors['topological']:.1f}")
        
        for iteration in range(self.max_iterations):
            # Perturb random point
            candidate_points = best_points.copy()
            idx = np.random.randint(0, len(candidate_points))
            candidate_points[idx] = self.perturb_point(candidate_points[idx], candidate_points, bounds)
            
            # Evaluate
            candidate_stats = self.compute_statistics(candidate_points)
            candidate_pd = self.compute_persistence(candidate_points)
            candidate_errors = self.compute_errors(original_stats, candidate_stats, original_pd, candidate_pd)
            
            # Accept if statistics improve
            if candidate_errors['statistical'] < best_stat_error:
                best_points = candidate_points
                best_errors = candidate_errors
                best_stat_error = candidate_errors['statistical']
                
                if (iteration + 1) % 100 == 0:
                    print(f"Iter {iteration+1}: Stat Err: {best_stat_error:.6f}, Topo Err: {best_errors['topological']:.1f}")
        
        print(f"Final - Stat Err: {best_stat_error:.6f}, Topo Err: {best_errors['topological']:.1f}")
        return best_points
    
    def optimize_density(self, original_points, final_points):
        """Optimize for balanced errors with density consideration."""
        print("\n--- DENSITY OPTIMIZATION ---")
        
        # Compute references
        original_stats = self.compute_statistics(original_points)
        original_pd = self.compute_persistence(original_points)
        
        # Get original bounds
        bounds = [
            (np.min(original_points[:, 0]), np.max(original_points[:, 0])),
            (np.min(original_points[:, 1]), np.max(original_points[:, 1]))
        ]
        
        best_points = final_points.copy()
        best_stats = self.compute_statistics(best_points)
        best_pd = self.compute_persistence(best_points)
        best_errors = self.compute_errors(original_stats, best_stats, original_pd, best_pd)
        best_density = self.compute_density_score(best_points)
        best_score = best_errors['statistical'] + best_errors['topological'] * 0.1 + best_density * 0.05
        
        print(f"Initial - Stat: {best_errors['statistical']:.6f}, Topo: {best_errors['topological']:.1f}, Density: {best_density:.4f}")
        
        for iteration in range(self.max_iterations):
            # Perturb random point
            candidate_points = best_points.copy()
            idx = np.random.randint(0, len(candidate_points))
            candidate_points[idx] = self.perturb_point(candidate_points[idx], candidate_points, bounds)
            
            # Evaluate
            candidate_stats = self.compute_statistics(candidate_points)
            candidate_pd = self.compute_persistence(candidate_points)
            candidate_errors = self.compute_errors(original_stats, candidate_stats, original_pd, candidate_pd)
            candidate_density = self.compute_density_score(candidate_points)
            candidate_score = candidate_errors['statistical'] + candidate_errors['topological'] * 0.1 + candidate_density * 0.05
            
            # Accept if combined score improves
            if candidate_score < best_score:
                best_points = candidate_points
                best_errors = candidate_errors
                best_density = candidate_density
                best_score = candidate_score
                
                if (iteration + 1) % 100 == 0:
                    print(f"Iter {iteration+1}: Stat: {best_errors['statistical']:.6f}, Topo: {best_errors['topological']:.1f}, Density: {best_density:.4f}")
        
        print(f"Final - Stat: {best_errors['statistical']:.6f}, Topo: {best_errors['topological']:.1f}, Density: {best_density:.4f}")
        return best_points
    
    def optimize_final_frame(self):
        """Optimize the final addition frame using all three strategies."""
        # Load original dataset
        original_csv = self.data_dir / f"{self.dataset_name}.csv"
        if not original_csv.exists():
            print(f"Error: Original dataset not found: {original_csv}")
            return
        
        # Find final addition frame
        csv_files = list(self.addition_dir.glob("frame_*.csv"))
        if not csv_files:
            print(f"Error: No addition frames found in {self.addition_dir}")
            return
        
        frame_numbers = [int(f.stem.split('_')[1]) for f in csv_files]
        final_frame_num = max(frame_numbers)
        final_csv = self.addition_dir / f"frame_{final_frame_num:03d}.csv"
        
        print("=" * 70)
        print(f"  FINAL FRAME OPTIMIZATION: {self.dataset_name.upper()}")
        print("=" * 70)
        print(f"Original dataset: {original_csv}")
        print(f"Final addition frame: {final_csv}")
        print(f"Perturbation strength: {self.perturbation_strength}")
        print(f"Max iterations: {self.max_iterations}")
        print("=" * 70)
        
        original_points = self.load_data(original_csv)
        final_points = self.load_data(final_csv)
        
        print(f"\nOriginal: {len(original_points)} points")
        print(f"Final addition: {len(final_points)} points ({100*len(final_points)/len(original_points):.1f}% of original)")
        
        # Optimize using three strategies
        topo_points = self.optimize_topology(original_points, final_points)
        stat_points = self.optimize_statistical(original_points, final_points)
        density_points = self.optimize_density(original_points, final_points)
        
        # Save results
        print("\n" + "=" * 70)
        print("  SAVING OPTIMIZED FRAMES")
        print("=" * 70)
        
        # Save CSVs
        topo_csv = self.output_dir / "final_addition_topo_opt.csv"
        stat_csv = self.output_dir / "final_addition_stat_opt.csv"
        density_csv = self.output_dir / "final_addition_density_opt.csv"
        
        pd.DataFrame(topo_points, columns=['x', 'y']).to_csv(topo_csv, index=False)
        pd.DataFrame(stat_points, columns=['x', 'y']).to_csv(stat_csv, index=False)
        pd.DataFrame(density_points, columns=['x', 'y']).to_csv(density_csv, index=False)
        
        print(f"Topology optimized: {topo_csv}")
        print(f"Statistical optimized: {stat_csv}")
        print(f"Density optimized: {density_csv}")
        
        print("\nDone!")


def main():
    """Main execution."""
    if len(sys.argv) < 2:
        print("Usage: python optimize_addition_final.py <dataset_name> [perturbation_strength] [max_iterations]")
        print("Example: python optimize_addition_final.py dino 0.5 500")
        print("\nNote: Optimizes the final frame from point addition")
        print("      Uses minimal perturbation strength for fine-tuning")
        sys.exit(1)
    
    dataset_name = sys.argv[1]
    perturbation_strength = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    max_iterations = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    
    optimizer = FinalFrameOptimizer(
        dataset_name,
        perturbation_strength=perturbation_strength,
        max_iterations=max_iterations
    )
    optimizer.optimize_final_frame()


if __name__ == "__main__":
    main()
