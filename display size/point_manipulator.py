"""
Base class for point manipulation (removal/addition) methods.

Provides common functionality for:
- Frame generation and CSV saving
- Final frame optimization (topology, statistical, density)
- Progress tracking

All methods follow the same pipeline:
1. Gradual manipulation (removal or addition)
2. Save all intermediate frames as CSV
3. Optimize final frame (3 strategies)
4. Save optimized results
"""

import numpy as np
import pandas as pd
from pathlib import Path
from abc import ABC, abstractmethod
from typing import Tuple, Dict, Optional
from scatterplot_data import ScatterplotData
from perturbator import Perturbator
from error_type import ErrorType


class PointManipulator(ABC):
    """
    Abstract base class for point manipulation methods.
    
    Subclasses must implement:
    - manipulate_step(): Define how to add/remove points at each step
    """
    
    def __init__(
        self,
        dataset_name: str,
        target_fraction: float,
        method_name: str,
        operation_type: str,  # "Removal" or "Addition"
        random_seed: int = 42
    ):
        """
        Initialize manipulator.
        
        Args:
            dataset_name: Name of dataset (e.g., "dino")
            target_fraction: Target fraction (0.25, 0.5, 1.25, 1.5)
            method_name: Method name (e.g., "FPS", "kNN", "DUPLICATE")
            operation_type: "Removal" or "Addition"
            random_seed: Random seed for reproducibility
        """
        self.dataset_name = dataset_name
        self.target_fraction = target_fraction
        self.method_name = method_name
        self.operation_type = operation_type
        self.random_seed = random_seed
        
        # Set random seed
        np.random.seed(random_seed)
        
        # Paths
        self.data_dir = Path("data")
        
        # Format percentage for path (0.25 -> "25%")
        pct_str = f"{int(target_fraction * 100)}%"
        self.output_dir = Path("Result_New") / operation_type / pct_str / method_name / dataset_name
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load original data
        original_csv = self.data_dir / f"{dataset_name}.csv"
        df = pd.read_csv(original_csv)
        self.original_points = df[['x', 'y']].values
        self.n_original = len(self.original_points)
        
        # Calculate target points
        self.n_target = int(self.n_original * target_fraction)
        
        # Calculate number of steps
        if operation_type == "Removal":
            self.n_steps = self.n_original - self.n_target + 1  # Include initial state
        else:  # Addition
            self.n_steps = self.n_target - self.n_original + 1  # Include initial state
        
        print(f"\n{'='*70}")
        print(f"  {operation_type.upper()}: {method_name}")
        print(f"  Dataset: {dataset_name}")
        print(f"  Target: {pct_str}")
        print(f"{'='*70}")
        print(f"Original points: {self.n_original}")
        print(f"Target points: {self.n_target}")
        print(f"Number of steps: {self.n_steps}")
        print(f"Output: {self.output_dir}")
        print()
    
    @abstractmethod
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """
        Perform one step of manipulation.
        
        Args:
            current_points: Current point cloud
            step: Current step number (0 = initial state)
        
        Returns:
            Updated point cloud after this step
        """
        pass
    
    def generate_frames(self) -> str:
        """
        Generate all intermediate frames and save as CSV.
        
        Returns:
            Path to final frame CSV
        """
        print("="*70)
        print("  GENERATING FRAMES")
        print("="*70)
        
        current_points = self.original_points.copy()
        
        for step in range(self.n_steps):
            # Save current state
            self._save_frame(current_points, step)
            
            # Progress
            if step % 10 == 0 or step == self.n_steps - 1:
                print(f"Frame {step}/{self.n_steps-1}: {len(current_points)} points")
            
            # Perform manipulation for next step (except at last step)
            if step < self.n_steps - 1:
                current_points = self.manipulate_step(current_points, step)
        
        final_frame_path = self.output_dir / f"frame_{self.n_steps-1:03d}.csv"
        print(f"\nAll frames saved. Final frame: {final_frame_path}")
        return str(final_frame_path)
    
    def optimize_final_frame(
        self,
        perturbation_strength: float = 0.5,
        max_iterations: int = 300
    ) -> Dict[str, str]:
        """
        Optimize the final frame using three strategies.
        
        Args:
            perturbation_strength: Perturbation strength for optimization
            max_iterations: Maximum iterations per optimization
        
        Returns:
            Dictionary mapping strategy names to output file paths
        """
        print("\n" + "="*70)
        print("  OPTIMIZING FINAL FRAME")
        print("="*70)
        
        # Load final frame
        final_frame_num = self.n_steps - 1
        final_csv = self.output_dir / f"frame_{final_frame_num:03d}.csv"
        df_final = pd.read_csv(final_csv)
        final_points = df_final[['x', 'y']].values
        
        # Create ScatterplotData objects
        original_data = ScatterplotData(self.original_points)
        final_data = ScatterplotData(final_points)
        
        # Initialize perturbator
        perturbator = Perturbator(magnitude_percent=perturbation_strength, random_seed=self.random_seed)
        
        results = {}
        
        # Optimize for each error type
        strategies = [
            (ErrorType.TOPOLOGICAL, "topo"),
            (ErrorType.STATISTICAL, "stat"),
            (ErrorType.DENSITY, "density")
        ]
        
        for error_type, name in strategies:
            print(f"\nOptimizing for {name}...")
            
            optimized_data, stats = perturbator.optimize_perturbation(
                final_data,
                original_data,
                error_type=error_type,
                n_attempts=max_iterations,
                verbose=False
            )
            
            # Save optimized result
            output_path = self.output_dir / f"final_{name}_opt.csv"
            df_opt = pd.DataFrame(optimized_data.current_points, columns=['x', 'y'])
            df_opt.to_csv(output_path, index=False)
            
            results[name] = str(output_path)
            print(f"  Saved: {output_path}")
            print(f"  Improvement: {stats['improvement_percent']:.2f}%")
        
        print("\n" + "="*70)
        print("  OPTIMIZATION COMPLETE")
        print("="*70)
        
        return results
    
    def _save_frame(self, points: np.ndarray, frame_num: int):
        """Save a single frame as CSV."""
        df = pd.DataFrame(points, columns=['x', 'y'])
        csv_path = self.output_dir / f"frame_{frame_num:03d}.csv"
        df.to_csv(csv_path, index=False)
    
    def run_complete_pipeline(
        self,
        perturbation_strength: float = 0.5,
        max_iterations: int = 300
    ) -> Dict:
        """
        Run complete pipeline: generate frames + optimize final.
        
        Args:
            perturbation_strength: Perturbation strength for optimization
            max_iterations: Maximum iterations per optimization
        
        Returns:
            Dictionary with paths to all generated files
        """
        # Step 1: Generate all frames
        final_frame_path = self.generate_frames()
        
        # Step 2: Optimize final frame
        optimized_paths = self.optimize_final_frame(
            perturbation_strength=perturbation_strength,
            max_iterations=max_iterations
        )
        
        return {
            'final_frame': final_frame_path,
            'optimized': optimized_paths,
            'output_dir': str(self.output_dir)
        }
