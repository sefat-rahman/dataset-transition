"""
Simplified Frame Generator: FPS Removal + Final Frame Optimization

New workflow:
1. Apply FPS gradual removal, save all frames as CSV + PNG visualizations
2. Load final FPS frame
3. Optimize final frame 3 ways: statistical, topological, density
4. Save 4 final CSVs + PNG visualizations for comparison
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import os
from typing import Tuple, Dict, List
from error_type import ErrorType
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from perturbator import Perturbator
from point_reducer import FPSOnlyReducer

# Try to import topology packages
try:
    from ripser import ripser
    from persim import plot_diagrams
    TOPOLOGY_AVAILABLE = True
except ImportError:
    TOPOLOGY_AVAILABLE = False


class SimplifiedFrameGenerator:
    """
    Simplified workflow for point reduction with final-frame optimization.
    
    Workflow:
        1. FPS gradual removal → save all frames as CSV
        2. Load final frame → optimize 3 ways (stat/topo/density)
        3. Save optimized results as CSV for later visualization
    """
    
    def __init__(
        self,
        dataset_name: str,
        final_fraction: float = 0.5,
        random_seed: int = 42
    ):
        """
        Initialize frame generator.
        
        Args:
            dataset_name: Name of dataset (e.g., 'dino')
            final_fraction: Fraction of points to keep (0.5 = 50%)
            random_seed: Random seed for reproducibility
        """
        self.dataset_name = dataset_name
        self.final_fraction = final_fraction
        self.random_seed = random_seed
        
        # Set up output directory
        self.output_dir = f"Result/{dataset_name}"
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Create FPS reducer for point removal
        self.fps_reducer = FPSOnlyReducer(random_seed=random_seed)
        
        # Create tools for optimization
        self.error_calc = ErrorMetrics()
        self.perturbator = Perturbator(magnitude_percent=5.0, random_seed=random_seed)
        
        print(f"\n{'='*70}")
        print(f"  SIMPLIFIED FRAME GENERATOR: {dataset_name.upper()}")
        print(f"{'='*70}")
    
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
    
    def _save_optimized_csv(self, points: np.ndarray, opt_type: str):
        """Save an optimized final frame as CSV."""
        df = pd.DataFrame(points, columns=['x', 'y'])
        csv_path = f"{self.output_dir}/final_{opt_type}.csv"
        df.to_csv(csv_path, index=False)
        return csv_path
    
    def _create_visualization(
        self,
        frame_num: int,
        current_points: np.ndarray,
        original_points: np.ndarray,
        title_suffix: str = ""
    ):
        """Create and save a visualization frame."""
        # Simple scatterplot
        fig, ax = plt.subplots(figsize=(8, 8))
        
        ax.scatter(current_points[:, 0], current_points[:, 1], s=20, alpha=0.7)
        ax.set_title(f'{self.dataset_name} - Frame {frame_num}{title_suffix}\nPoints: {len(current_points)}', 
                    fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
        ax.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
        ax.set_aspect('equal')
        
        # Save
        png_path = f"{self.output_dir}/frame_{frame_num:03d}.png"
        plt.savefig(png_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        
        return png_path
    
    def _create_final_visualization(
        self,
        points: np.ndarray,
        original_points: np.ndarray,
        opt_type: str,
        stats: Dict
    ):
        """Create visualization for optimized final frame."""
        # Simple scatterplot with stats
        fig, ax = plt.subplots(figsize=(8, 8))
        
        ax.scatter(points[:, 0], points[:, 1], s=20, alpha=0.7)
        
        title = f'{self.dataset_name} - {opt_type.replace("_", " ").title()}\n'
        title += f'Points: {len(points)}'
        if stats:
            title += f' | Error: {stats["best_error"]:.6f} | Improvement: {stats["improvement_percent"]:.1f}%'
        
        ax.set_title(title, fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.set_xlim([original_points[:, 0].min() - 5, original_points[:, 0].max() + 5])
        ax.set_ylim([original_points[:, 1].min() - 5, original_points[:, 1].max() + 5])
        ax.set_aspect('equal')
        
        # Save
        png_path = f"{self.output_dir}/final_{opt_type}.png"
        plt.savefig(png_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        
        return png_path
    
    def step1_generate_fps_frames(self):
        """
        Step 1: Generate all FPS frames and save as CSV.
        
        Returns:
            Tuple of (original_points, final_fps_points, num_frames)
        """
        print(f"\n{'='*70}")
        print("  STEP 1: FPS GRADUAL REMOVAL")
        print(f"{'='*70}")
        
        # Load data
        original_points = self.load_data()
        n_initial = len(original_points)
        n_final = int(n_initial * self.final_fraction)
        total_to_remove = n_initial - n_final
        
        print(f"\nDataset: {self.dataset_name}")
        print(f"Original points: {n_initial}")
        print(f"Final points: {n_final} ({self.final_fraction*100:.0f}%)")
        print(f"Total to remove: {total_to_remove}")
        print(f"Output: {self.output_dir}")
        
        # Initialize
        current_points = original_points.copy()
        
        # Save initial frame (frame 0)
        csv_path = self._save_frame_csv(current_points, 0)
        png_path = self._create_visualization(0, current_points, original_points)
        print(f"\nFrame 0/{total_to_remove}: {len(current_points)} points")
        print(f"  CSV: {csv_path}")
        print(f"  PNG: {png_path}")
        
        # Gradual removal (remove 1 point per step using FPS)
        for step in range(1, total_to_remove + 1):
            # Use FPS reducer to remove 1 point
            current_points, metadata = self.fps_reducer.reduce_points(
                current_points, original_points, n_to_remove=1
            )
            
            # Save frame (CSV + PNG)
            csv_path = self._save_frame_csv(current_points, step)
            png_path = self._create_visualization(step, current_points, original_points)
            
            if step % 10 == 0 or step == total_to_remove:
                print(f"Frame {step}/{total_to_remove}: {len(current_points)} points")
                print(f"  CSV: {csv_path}")
                print(f"  PNG: {png_path}")
        
        print(f"\n✓ Step 1 Complete: Generated {total_to_remove + 1} FPS frames")
        print(f"  All frames saved as CSV in: {self.output_dir}")
        
        return original_points, current_points, total_to_remove + 1
    
    def step2_optimize_final_frame(
        self,
        original_points: np.ndarray,
        final_fps_points: np.ndarray
    ):
        """
        Step 2: Optimize final FPS frame using 3 different error types.
        
        Args:
            original_points: Original full dataset
            final_fps_points: Final frame from FPS removal
            
        Returns:
            Dict with optimized results for each error type
        """
        print(f"\n{'='*70}")
        print("  STEP 2: OPTIMIZE FINAL FRAME")
        print(f"{'='*70}")
        
        # Wrap in ScatterplotData objects
        original_data = ScatterplotData(original_points.copy())
        final_fps_data = ScatterplotData(final_fps_points.copy())
        
        # Save FPS-only result
        csv_path = self._save_optimized_csv(final_fps_points, "fps_only")
        png_path = self._create_final_visualization(
            final_fps_points, original_points, "fps_only", None
        )
        print(f"\n[FPS Only]")
        print(f"  CSV: {csv_path}")
        print(f"  PNG: {png_path}")
        
        # Calculate errors before optimization
        stat_errors_before = self.error_calc.compare_datasets(original_data, final_fps_data)
        topo_errors_before = self.error_calc.compare_datasets_with_topology(original_data, final_fps_data)
        dens_errors_before = self.error_calc.calculate_density_errors(
            original_points, final_fps_points, grid_size=(10, 10)
        )
        
        print(f"\nErrors BEFORE optimization (FPS only):")
        print(f"  Statistical: {stat_errors_before['normalized_error']:.6f}")
        print(f"  Topological: {topo_errors_before['topological_error']:.6f}")
        print(f"  Density: {self.error_calc.normalize_density_error(dens_errors_before):.6f}")
        
        results = {}
        
        # Optimization 1: Statistical
        print(f"\n{'='*70}")
        print("  OPTIMIZATION 1: STATISTICAL ERROR")
        print(f"{'='*70}")
        
        stat_optimized_data = ScatterplotData(final_fps_points.copy())
        optimized, stats = self.perturbator.optimize_perturbation(
            current_data=stat_optimized_data,
            original_data=original_data,
            error_type=ErrorType.STATISTICAL,
            n_attempts=50,
            grid_size=(10, 10)
        )
        
        csv_path = self._save_optimized_csv(optimized.current_points, "stat_opt")
        png_path = self._create_final_visualization(
            optimized.current_points, original_points, "stat_opt", stats
        )
        print(f"\n✓ Statistical optimization complete")
        print(f"  Initial error: {stats['initial_error']:.6f}")
        print(f"  Best error: {stats['best_error']:.6f}")
        print(f"  Improvement: {stats['improvement_percent']:.1f}%")
        print(f"  CSV: {csv_path}")
        print(f"  PNG: {png_path}")
        
        results['statistical'] = {
            'points': optimized.current_points,
            'stats': stats,
            'csv_path': csv_path
        }
        
        # Optimization 2: Topological
        print(f"\n{'='*70}")
        print("  OPTIMIZATION 2: TOPOLOGICAL ERROR")
        print(f"{'='*70}")
        
        topo_optimized_data = ScatterplotData(final_fps_points.copy())
        optimized, stats = self.perturbator.optimize_perturbation(
            current_data=topo_optimized_data,
            original_data=original_data,
            error_type=ErrorType.TOPOLOGICAL,
            n_attempts=20,
            grid_size=(10, 10)
        )
        
        csv_path = self._save_optimized_csv(optimized.current_points, "topo_opt")
        png_path = self._create_final_visualization(
            optimized.current_points, original_points, "topo_opt", stats
        )
        print(f"\n✓ Topological optimization complete")
        print(f"  Initial error: {stats['initial_error']:.6f}")
        print(f"  Best error: {stats['best_error']:.6f}")
        print(f"  Improvement: {stats['improvement_percent']:.1f}%")
        print(f"  CSV: {csv_path}")
        print(f"  PNG: {png_path}")
        
        results['topological'] = {
            'points': optimized.current_points,
            'stats': stats,
            'csv_path': csv_path
        }
        
        # Optimization 3: Density
        print(f"\n{'='*70}")
        print("  OPTIMIZATION 3: DENSITY ERROR")
        print(f"{'='*70}")
        
        dens_optimized_data = ScatterplotData(final_fps_points.copy())
        optimized, stats = self.perturbator.optimize_perturbation(
            current_data=dens_optimized_data,
            original_data=original_data,
            error_type=ErrorType.DENSITY,
            n_attempts=30,
            grid_size=(10, 10)
        )
        
        csv_path = self._save_optimized_csv(optimized.current_points, "density_opt")
        png_path = self._create_final_visualization(
            optimized.current_points, original_points, "density_opt", stats
        )
        print(f"\n✓ Density optimization complete")
        print(f"  Initial error: {stats['initial_error']:.6f}")
        print(f"  Best error: {stats['best_error']:.6f}")
        print(f"  Improvement: {stats['improvement_percent']:.1f}%")
        print(f"  CSV: {csv_path}")
        print(f"  PNG: {png_path}")
        
        results['density'] = {
            'points': optimized.current_points,
            'stats': stats,
            'csv_path': csv_path
        }
        
        print(f"\n✓ Step 2 Complete: All 3 optimizations done")
        
        return results
    
    def generate_all(self):
        """Run the complete workflow."""
        print(f"\n{'='*70}")
        print(f"  COMPLETE WORKFLOW: {self.dataset_name.upper()}")
        print(f"{'='*70}")
        
        # Step 1: FPS gradual removal
        original_points, final_fps_points, num_frames = self.step1_generate_fps_frames()
        
        # Step 2: Optimize final frame
        results = self.step2_optimize_final_frame(original_points, final_fps_points)
        
        # Summary
        print(f"\n{'='*70}")
        print("  WORKFLOW COMPLETE")
        print(f"{'='*70}")
        print(f"\nDataset: {self.dataset_name}")
        print(f"Output directory: {self.output_dir}")
        print(f"\nGenerated Files:")
        print(f"  - {num_frames} FPS frames:")
        print(f"    • CSV: frame_000.csv to frame_{num_frames-1:03d}.csv")
        print(f"    • PNG: frame_000.png to frame_{num_frames-1:03d}.png")
        print(f"  - 4 final optimized files (CSV + PNG):")
        print(f"    • final_fps_only.csv/.png (baseline)")
        print(f"    • final_stat_opt.csv/.png (statistical optimization)")
        print(f"    • final_topo_opt.csv/.png (topological optimization)")
        print(f"    • final_density_opt.csv/.png (density optimization)")
        print(f"\nOptimization Results:")
        for opt_type, data in results.items():
            stats = data['stats']
            print(f"  {opt_type.title()}:")
            print(f"    Error: {stats['initial_error']:.6f} → {stats['best_error']:.6f}")
            print(f"    Improvement: {stats['improvement_percent']:.1f}%")
        
        print(f"\n{'='*70}")
        
        return results


def main():
    """Main entry point."""
    # All available datasets
    datasets = [
        "dino", "bullseye", "circle", "star", "x",
        "dots", "h_lines", "v_lines", "wide_lines", "high_lines",
        "slant_up", "slant_down", "slant", "big_slant",
        "down_parab", "random"
    ]
    
    # For testing, start with just dino
    # datasets = ["dino"]
    
    print("=" * 70)
    print("  SIMPLIFIED FRAME GENERATOR")
    print("  FPS Removal + Final Frame Optimization")
    print("=" * 70)
    print(f"\nDatasets to process: {len(datasets)}")
    print(f"Datasets: {', '.join(datasets)}")
    
    # Process all datasets
    for i, dataset in enumerate(datasets, 1):
        print(f"\n{'='*70}")
        print(f"[{i}/{len(datasets)}] Processing: {dataset}")
        print(f"{'='*70}")
        
        try:
            generator = SimplifiedFrameGenerator(
                dataset_name=dataset,
                final_fraction=0.5,
                random_seed=42
            )
            
            results = generator.generate_all()
            print(f"\n✓ Successfully completed {dataset}")
            
        except Exception as e:
            print(f"\n✗ ERROR processing {dataset}: {e}")
            import traceback
            traceback.print_exc()
            print(f"Continuing with next dataset...")
    
    print("\n" + "=" * 70)
    print("  ALL PROCESSING COMPLETE")
    print(f"  Processed {len(datasets)} datasets")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
