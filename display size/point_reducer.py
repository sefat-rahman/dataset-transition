"""
Base class and implementations for point reduction strategies.
"""

import numpy as np
from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

from scatterplot_data import ScatterplotData
from point_selector import PointSelector
from selection_strategy import SelectionStrategy
from error_metrics import ErrorMetrics
from error_type import ErrorType
from perturbator import Perturbator
from perturbation_strategy import PerturbationStrategy


class PointReducer(ABC):
    """
    Abstract base class for point reduction strategies.
    
    Each strategy removes points from a dataset while potentially
    optimizing for different objectives (topology, statistics, etc.).
    """
    
    def __init__(self, random_seed: int = 42):
        """
        Initialize the reducer.
        
        Args:
            random_seed: Random seed for reproducibility
        """
        self.selector = PointSelector(random_seed=random_seed)
        self.error_calc = ErrorMetrics()
        self.random_seed = random_seed
        np.random.seed(random_seed)
    
    @abstractmethod
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Reduce points from the dataset.
        
        Args:
            current_points: Current point set (N x 2)
            original_points: Original point set for reference (M x 2)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of:
                - New point set after reduction (N-n_to_remove x 2)
                - Metadata dictionary with information about the reduction
        """
        pass
    
    def calculate_errors(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray
    ) -> Dict[str, float]:
        """
        Calculate all errors compared to original.
        
        Args:
            current_points: Current point set
            original_points: Original point set
            
        Returns:
            Dictionary with error values
        """
        # Calculate statistics for return
        orig_stats = {
            'mean_x': np.mean(original_points[:, 0]),
            'mean_y': np.mean(original_points[:, 1]),
            'std_x': np.std(original_points[:, 0]),
            'std_y': np.std(original_points[:, 1]),
            'correlation': np.corrcoef(original_points[:, 0], original_points[:, 1])[0, 1]
        }
        
        curr_stats = {
            'mean_x': np.mean(current_points[:, 0]),
            'mean_y': np.mean(current_points[:, 1]),
            'std_x': np.std(current_points[:, 0]),
            'std_y': np.std(current_points[:, 1]),
            'correlation': np.corrcoef(current_points[:, 0], current_points[:, 1])[0, 1]
        }
        
        # Use compare_datasets_complete for all error calculations
        current_data = ScatterplotData(current_points)
        original_data = ScatterplotData(original_points)
        all_errors = self.error_calc.compare_datasets_complete(
            original_data, current_data, use_current=True
        )
        
        return {
            'statistical': all_errors['normalized_error'],
            'topological': all_errors['topological_error'],
            'density': all_errors['density_error'],
            'orig_stats': orig_stats,
            'curr_stats': curr_stats
        }


class FPSOnlyReducer(PointReducer):
    """
    Strategy 1: FPS only - no optimization.
    
    Simply removes points using FPS, records what happens.
    No perturbation or optimization.
    """
    
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Remove points using FPS only.
        
        Args:
            current_points: Current point set
            original_points: Original point set (for reference only)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of (reduced_points, metadata)
        """
        # Use FPS to select which points to KEEP
        n_to_keep = len(current_points) - n_to_remove
        
        # Select points to keep using FPS
        current_data = ScatterplotData(current_points)
        indices_to_remove = self.selector.select_points_to_remove(
            current_data,
            n_to_remove,
            SelectionStrategy.FPS_BASED
        )
        
        # Create mask for points to keep
        mask = np.ones(len(current_points), dtype=bool)
        mask[indices_to_remove] = False
        new_points = current_points[mask]
        
        metadata = {
            'strategy': 'FPS_ONLY',
            'removed_indices': indices_to_remove,
            'n_removed': n_to_remove,
            'perturbation_applied': False
        }
        
        return new_points, metadata


class FPSTopoOptReducer(PointReducer):
    """
    Strategy 2: FPS + Topological optimization.
    
    Removes points using FPS, then applies random perturbation
    to minimize topological error from the original frame.
    """
    
    def __init__(self, random_seed: int = 42, max_iterations: int = 100):
        """
        Initialize with perturbation parameters.
        
        Args:
            random_seed: Random seed
            max_iterations: Maximum perturbation iterations
        """
        super().__init__(random_seed)
        self.max_iterations = max_iterations
        self.perturbator = Perturbator(
            magnitude_percent=5.0,
            random_seed=random_seed
        )
    
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Remove points using FPS, then optimize topology.
        
        Args:
            current_points: Current point set
            original_points: Original point set (optimization target)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of (optimized_points, metadata)
        """
        # Step 1: Use FPS to remove points
        n_to_keep = len(current_points) - n_to_remove
        current_data = ScatterplotData(current_points)
        indices_to_remove = self.selector.select_points_to_remove(
            current_data,
            n_to_remove,
            SelectionStrategy.FPS_BASED
        )
        
        # Create mask for points to keep
        mask = np.ones(len(current_points), dtype=bool)
        mask[indices_to_remove] = False
        fps_points = current_points[mask]
        
        # Step 2: Optimize topology through perturbation
        # Target: minimize topological error vs ORIGINAL
        reduced_data = ScatterplotData(fps_points)
        original_data = ScatterplotData(original_points)
        
        optimized_data, stats = self.perturbator.optimize_perturbation(
            reduced_data,
            original_data,
            error_type=ErrorType.TOPOLOGICAL,
            n_attempts=self.max_iterations,
            strategy=PerturbationStrategy.RANDOM,
            verbose=False
        )
        
        metadata = {
            'strategy': 'FPS_TOPO_OPT',
            'removed_indices': indices_to_remove,
            'n_removed': n_to_remove,
            'perturbation_applied': True,
            'optimization_target': 'topological',
            'optimization_stats': stats
        }
        
        return optimized_data.current_points, metadata


class FPSStatOptReducer(PointReducer):
    """
    Strategy 3: FPS + Statistical optimization.
    
    Removes points using FPS, then applies random perturbation
    to minimize statistical error from the original frame.
    """
    
    def __init__(self, random_seed: int = 42, max_iterations: int = 100):
        """
        Initialize with perturbation parameters.
        
        Args:
            random_seed: Random seed
            max_iterations: Maximum perturbation iterations
        """
        super().__init__(random_seed)
        self.max_iterations = max_iterations
        self.perturbator = Perturbator(
            magnitude_percent=5.0,
            random_seed=random_seed
        )
    
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Remove points using FPS, then optimize statistics.
        
        Args:
            current_points: Current point set
            original_points: Original point set (optimization target)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of (optimized_points, metadata)
        """
        # Step 1: Use FPS to remove points
        n_to_keep = len(current_points) - n_to_remove
        current_data = ScatterplotData(current_points)
        indices_to_remove = self.selector.select_points_to_remove(
            current_data,
            n_to_remove,
            SelectionStrategy.FPS_BASED
        )
        
        # Create mask for points to keep
        mask = np.ones(len(current_points), dtype=bool)
        mask[indices_to_remove] = False
        fps_points = current_points[mask]
        
        # Step 2: Optimize statistics through perturbation
        # Target: minimize statistical error vs ORIGINAL
        reduced_data = ScatterplotData(fps_points)
        original_data = ScatterplotData(original_points)
        
        optimized_data, stats = self.perturbator.optimize_perturbation(
            reduced_data,
            original_data,
            error_type=ErrorType.STATISTICAL,
            n_attempts=self.max_iterations,
            strategy=PerturbationStrategy.RANDOM,
            verbose=False
        )
        
        metadata = {
            'strategy': 'FPS_STAT_OPT',
            'removed_indices': indices_to_remove,
            'n_removed': n_to_remove,
            'perturbation_applied': True,
            'optimization_target': 'statistical',
            'optimization_stats': stats
        }
        
        return optimized_data.current_points, metadata


class FPSStatOptFinalReducer(PointReducer):
    """
    Strategy 4: FPS + Final frame statistical optimization.
    
    Removes points using FPS step-by-step, but ONLY applies perturbation
    at the very end (when all points have been removed).
    """
    
    def __init__(self, random_seed: int = 42, max_iterations: int = 50, total_to_remove: int = 71):
        """
        Initialize with perturbation parameters.
        
        Args:
            random_seed: Random seed
            max_iterations: Maximum perturbation iterations (more iterations for final opt)
            total_to_remove: Total number of points that will be removed (to detect final frame)
        """
        super().__init__(random_seed)
        self.max_iterations = max_iterations
        self.total_to_remove = total_to_remove
        self.points_removed_so_far = 0
        self.perturbator = Perturbator(
            magnitude_percent=5.0,
            random_seed=random_seed
        )
    
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Remove points using FPS, optimize ONLY at final frame.
        
        Args:
            current_points: Current point set
            original_points: Original point set (optimization target)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of (optimized_points, metadata)
        """
        # Step 1: Use FPS to remove points
        current_data = ScatterplotData(current_points)
        indices_to_remove = self.selector.select_points_to_remove(
            current_data,
            n_to_remove,
            SelectionStrategy.FPS_BASED
        )
        
        # Create mask for points to keep
        mask = np.ones(len(current_points), dtype=bool)
        mask[indices_to_remove] = False
        fps_points = current_points[mask]
        
        # Track how many points removed so far
        self.points_removed_so_far += n_to_remove
        
        # Check if this is the final frame
        is_final_frame = (self.points_removed_so_far >= self.total_to_remove)
        
        metadata = {
            'strategy': 'FPS_STAT_OPT_FINAL',
            'removed_indices': indices_to_remove,
            'n_removed': n_to_remove,
            'perturbation_applied': False,
            'optimization_target': 'statistical',
            'is_final_frame': is_final_frame
        }
        
        # Step 2: Optimize ONLY if final frame
        if is_final_frame:
            reduced_data = ScatterplotData(fps_points)
            original_data = ScatterplotData(original_points)
            
            optimized_data, stats = self.perturbator.optimize_perturbation(
                reduced_data,
                original_data,
                error_type=ErrorType.STATISTICAL,
                n_attempts=self.max_iterations,
                strategy=PerturbationStrategy.RANDOM,
                verbose=False
            )
            
            metadata['perturbation_applied'] = True
            metadata['optimization_stats'] = stats
            
            return optimized_data.current_points, metadata
        
        # Not final frame - just return FPS result
        return fps_points, metadata


class FPSTopoOptFinalReducer(PointReducer):
    """
    Strategy 5: FPS + Final frame topological optimization.
    
    Removes points using FPS step-by-step, but ONLY applies perturbation
    at the very end (when all points have been removed).
    """
    
    def __init__(self, random_seed: int = 42, max_iterations: int = 20, total_to_remove: int = 71):
        """
        Initialize with perturbation parameters.
        
        Args:
            random_seed: Random seed
            max_iterations: Maximum perturbation iterations (fewer for topo - it's slow)
            total_to_remove: Total number of points that will be removed (to detect final frame)
        """
        super().__init__(random_seed)
        self.max_iterations = max_iterations
        self.total_to_remove = total_to_remove
        self.points_removed_so_far = 0
        self.perturbator = Perturbator(
            magnitude_percent=5.0,
            random_seed=random_seed
        )
    
    def reduce_points(
        self,
        current_points: np.ndarray,
        original_points: np.ndarray,
        n_to_remove: int
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Remove points using FPS, optimize ONLY at final frame.
        
        Args:
            current_points: Current point set
            original_points: Original point set (optimization target)
            n_to_remove: Number of points to remove
            
        Returns:
            Tuple of (optimized_points, metadata)
        """
        # Step 1: Use FPS to remove points
        current_data = ScatterplotData(current_points)
        indices_to_remove = self.selector.select_points_to_remove(
            current_data,
            n_to_remove,
            SelectionStrategy.FPS_BASED
        )
        
        # Create mask for points to keep
        mask = np.ones(len(current_points), dtype=bool)
        mask[indices_to_remove] = False
        fps_points = current_points[mask]
        
        # Track how many points removed so far
        self.points_removed_so_far += n_to_remove
        
        # Check if this is the final frame
        is_final_frame = (self.points_removed_so_far >= self.total_to_remove)
        
        metadata = {
            'strategy': 'FPS_TOPO_OPT_FINAL',
            'removed_indices': indices_to_remove,
            'n_removed': n_to_remove,
            'perturbation_applied': False,
            'optimization_target': 'topological',
            'is_final_frame': is_final_frame
        }
        
        # Step 2: Optimize ONLY if final frame
        if is_final_frame:
            reduced_data = ScatterplotData(fps_points)
            original_data = ScatterplotData(original_points)
            
            optimized_data, stats = self.perturbator.optimize_perturbation(
                reduced_data,
                original_data,
                error_type=ErrorType.TOPOLOGICAL,
                n_attempts=self.max_iterations,
                strategy=PerturbationStrategy.RANDOM,
                verbose=False
            )
            
            metadata['perturbation_applied'] = True
            metadata['optimization_stats'] = stats
            
            return optimized_data.current_points, metadata
        
        # Not final frame - just return FPS result
        return fps_points, metadata
