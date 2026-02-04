"""
Perturbator Module

Provides intelligent point perturbation strategies to improve dataset quality
after point removal by optimizing for specific error metrics.
"""

import numpy as np
from typing import Optional, Tuple, Dict
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from error_type import ErrorType
from perturbation_strategy import PerturbationStrategy


class Perturbator:
    """
    Point perturbation system for dataset optimization.
    
    Applies controlled perturbations to existing points to minimize
    error metrics while maintaining dataset structure.
    
    Attributes:
        error_calculator (ErrorMetrics): For evaluating perturbation quality
        random_seed (int, optional): Seed for reproducibility
        magnitude_percent (float): Perturbation magnitude as % of data range
    
    Usage:
        perturbator = Perturbator(magnitude_percent=5.0, random_seed=42)
        optimized = perturbator.optimize_perturbation(
            current_data,
            original_data,
            error_type=ErrorType.STATISTICAL,
            n_attempts=20
        )
    """
    
    def __init__(
        self,
        magnitude_percent: float = 5.0,
        random_seed: Optional[int] = None
    ):
        """
        Initialize perturbator.
        
        Args:
            magnitude_percent: Perturbation magnitude as % of data range (default: 5.0)
            random_seed: Random seed for reproducibility (optional)
        """
        self.error_calculator = ErrorMetrics()
        self.magnitude_percent = magnitude_percent
        self.random_seed = random_seed
        
        if random_seed is not None:
            np.random.seed(random_seed)
        
        # Statistics tracking
        self.last_optimization_stats = None
    
    def apply_perturbation(
        self,
        data: ScatterplotData,
        strategy: PerturbationStrategy = PerturbationStrategy.RANDOM,
        magnitude: Optional[float] = None,
        subset_indices: Optional[np.ndarray] = None
    ) -> ScatterplotData:
        """
        Apply single perturbation to dataset.
        
        Args:
            data: Dataset to perturb
            strategy: Perturbation strategy to use
            magnitude: Custom magnitude (if None, uses self.magnitude_percent)
            subset_indices: If provided, only perturb these point indices
        
        Returns:
            New ScatterplotData with perturbed points
        """
        if magnitude is None:
            magnitude = self._calculate_magnitude(data)
        
        points = data.current_points.copy()
        
        if strategy == PerturbationStrategy.RANDOM:
            perturbed_points = self._apply_random_perturbation(
                points, magnitude, subset_indices
            )
        else:
            raise ValueError(f"Unsupported strategy: {strategy}")
        
        return ScatterplotData(perturbed_points)
    
    def optimize_perturbation(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        error_type: ErrorType = ErrorType.STATISTICAL,
        n_attempts: int = 20,
        strategy: PerturbationStrategy = PerturbationStrategy.RANDOM,
        grid_size: Tuple[int, int] = (10, 10),
        verbose: bool = False
    ) -> Tuple[ScatterplotData, Dict]:
        """
        Optimize perturbation by trying multiple attempts and keeping the best.
        
        Args:
            current_data: Current dataset state (after point removal)
            original_data: Original reference dataset
            error_type: Error metric to minimize
            n_attempts: Number of perturbation attempts (default: 20)
            strategy: Perturbation strategy to use
            grid_size: Grid size for density calculations
            verbose: Print progress information
        
        Returns:
            Tuple of (best_perturbed_data, optimization_stats)
            
        Optimization stats dictionary contains:
            - initial_error: Error before perturbation
            - best_error: Best error found
            - improvement: Error reduction
            - best_attempt: Which attempt was best
            - all_errors: List of all errors tried
        """
        # Calculate initial error
        initial_error = self._calculate_error(
            current_data, original_data, error_type, grid_size
        )
        
        if verbose:
            print(f"Initial error ({error_type.name}): {initial_error:.6f}")
            print(f"Trying {n_attempts} perturbation attempts...")
        
        # Track best result
        best_data = current_data
        best_error = initial_error
        best_attempt = 0
        all_errors = [initial_error]
        
        # Calculate perturbation magnitude
        magnitude = self._calculate_magnitude(current_data)
        
        # Try multiple perturbations
        for attempt in range(n_attempts):
            # Apply perturbation
            perturbed_data = self.apply_perturbation(
                current_data, strategy=strategy, magnitude=magnitude
            )
            
            # Calculate error
            error = self._calculate_error(
                perturbed_data, original_data, error_type, grid_size
            )
            all_errors.append(error)
            
            # Keep if better
            if error < best_error:
                best_error = error
                best_data = perturbed_data
                best_attempt = attempt + 1
                
                if verbose:
                    print(f"  Attempt {attempt+1}: {error:.6f} ✓ (new best)")
            elif verbose and (attempt + 1) % 5 == 0:
                print(f"  Attempt {attempt+1}: {error:.6f}")
        
        # Calculate improvement
        improvement = initial_error - best_error
        improvement_percent = (improvement / initial_error * 100) if initial_error > 0 else 0
        
        if verbose:
            print(f"\nOptimization complete!")
            print(f"  Best error: {best_error:.6f} (attempt {best_attempt})")
            print(f"  Improvement: {improvement:.6f} ({improvement_percent:.2f}%)")
        
        # Store statistics
        stats = {
            'initial_error': initial_error,
            'best_error': best_error,
            'improvement': improvement,
            'improvement_percent': improvement_percent,
            'best_attempt': best_attempt,
            'n_attempts': n_attempts,
            'all_errors': all_errors,
            'error_type': error_type.name,
            'strategy': strategy.name,
            'magnitude_percent': self.magnitude_percent
        }
        
        self.last_optimization_stats = stats
        
        return best_data, stats
    
    def batch_optimize(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        n_iterations: int = 5,
        n_attempts_per_iter: int = 10,
        error_type: ErrorType = ErrorType.STATISTICAL,
        strategy: PerturbationStrategy = PerturbationStrategy.RANDOM,
        grid_size: Tuple[int, int] = (10, 10),
        verbose: bool = False
    ) -> Tuple[ScatterplotData, Dict]:
        """
        Perform multiple rounds of optimization (iterative improvement).
        
        Each iteration starts from the best result of the previous iteration.
        
        Args:
            current_data: Current dataset state
            original_data: Original reference dataset
            n_iterations: Number of optimization rounds
            n_attempts_per_iter: Attempts per iteration
            error_type: Error metric to minimize
            strategy: Perturbation strategy
            grid_size: Grid size for density
            verbose: Print progress
        
        Returns:
            Tuple of (best_data, optimization_stats)
        """
        if verbose:
            print(f"Starting batch optimization: {n_iterations} iterations")
            print(f"  {n_attempts_per_iter} attempts per iteration")
            print(f"  Optimizing for: {error_type.name}\n")
        
        best_data = current_data
        iteration_stats = []
        
        for iteration in range(n_iterations):
            if verbose:
                print(f"=== Iteration {iteration + 1}/{n_iterations} ===")
            
            # Optimize from current best
            best_data, stats = self.optimize_perturbation(
                best_data,
                original_data,
                error_type=error_type,
                n_attempts=n_attempts_per_iter,
                strategy=strategy,
                grid_size=grid_size,
                verbose=verbose
            )
            
            iteration_stats.append(stats)
            
            if verbose:
                print()
        
        # Combine statistics
        combined_stats = {
            'n_iterations': n_iterations,
            'n_attempts_per_iter': n_attempts_per_iter,
            'total_attempts': n_iterations * n_attempts_per_iter,
            'initial_error': iteration_stats[0]['initial_error'],
            'final_error': iteration_stats[-1]['best_error'],
            'total_improvement': iteration_stats[0]['initial_error'] - iteration_stats[-1]['best_error'],
            'iteration_stats': iteration_stats,
            'error_type': error_type.name
        }
        
        if combined_stats['initial_error'] > 0:
            combined_stats['total_improvement_percent'] = (
                combined_stats['total_improvement'] / combined_stats['initial_error'] * 100
            )
        else:
            combined_stats['total_improvement_percent'] = 0
        
        return best_data, combined_stats
    
    # ==================== Internal Methods ====================
    
    def _apply_random_perturbation(
        self,
        points: np.ndarray,
        magnitude: float,
        subset_indices: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """
        Apply random perturbations to points.
        
        Args:
            points: Points array (N x 2)
            magnitude: Perturbation magnitude
            subset_indices: If provided, only perturb these indices
        
        Returns:
            Perturbed points array
        """
        perturbed = points.copy()
        
        if subset_indices is None:
            # Perturb all points
            perturbations = np.random.uniform(
                -magnitude, magnitude,
                size=points.shape
            )
            perturbed += perturbations
        else:
            # Perturb only subset
            n_subset = len(subset_indices)
            perturbations = np.random.uniform(
                -magnitude, magnitude,
                size=(n_subset, 2)
            )
            perturbed[subset_indices] += perturbations
        
        return perturbed
    
    def _calculate_magnitude(self, data: ScatterplotData) -> float:
        """
        Calculate perturbation magnitude based on data range.
        
        Args:
            data: Dataset
        
        Returns:
            Magnitude value
        """
        points = data.current_points
        
        # Calculate data range
        x_range = np.ptp(points[:, 0])  # peak-to-peak (max - min)
        y_range = np.ptp(points[:, 1])
        avg_range = (x_range + y_range) / 2
        
        # Magnitude as percentage of range
        magnitude = avg_range * (self.magnitude_percent / 100.0)
        
        return magnitude
    
    def _calculate_error(
        self,
        candidate_data: ScatterplotData,
        original_data: ScatterplotData,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> float:
        """
        Calculate error for a candidate perturbation.
        
        Args:
            candidate_data: Dataset after perturbation (reduced + perturbed)
            original_data: Original reference (full original dataset)
            error_type: Error metric to calculate
            grid_size: Grid size for density
        
        Returns:
            Error value (lower is better)
        """
        if error_type == ErrorType.STATISTICAL:
            # compare_datasets already returns normalized_error
            errors = self.error_calculator.compare_datasets(
                original_data, candidate_data, use_current=True
            )
            return errors['normalized_error']
        
        elif error_type == ErrorType.TOPOLOGICAL:
            # compare_datasets_with_topology returns topological_error
            errors = self.error_calculator.compare_datasets_with_topology(
                original_data, candidate_data, use_current=True
            )
            return errors['topological_error']
        
        elif error_type == ErrorType.DENSITY:
            # calculate_density_errors needs points, then normalize
            errors = self.error_calculator.calculate_density_errors(
                original_data.current_points,
                candidate_data.current_points,
                grid_size=grid_size
            )
            return self.error_calculator.normalize_density_error(errors)
        
        elif error_type == ErrorType.COMBINED:
            errors = self.error_calculator.compare_datasets_complete(
                original_data, candidate_data, grid_size=grid_size
            )
            return errors['combined_error_all']
        
        else:
            raise ValueError(f"Unknown error type: {error_type}")
    
    def get_last_stats(self) -> Optional[Dict]:
        """
        Get statistics from last optimization run.
        
        Returns:
            Statistics dictionary or None if no optimization run yet
        """
        return self.last_optimization_stats


# ==================== Convenience Functions ====================

def quick_optimize(
    data_after_removal: ScatterplotData,
    original_data: ScatterplotData,
    error_type: ErrorType = ErrorType.STATISTICAL,
    n_attempts: int = 20,
    magnitude_percent: float = 5.0
) -> ScatterplotData:
    """
    Quick perturbation optimization with default settings.
    
    Args:
        data_after_removal: Dataset after point removal
        original_data: Original reference
        error_type: Error to minimize
        n_attempts: Number of attempts
        magnitude_percent: Perturbation magnitude %
    
    Returns:
        Optimized dataset
    """
    perturbator = Perturbator(magnitude_percent=magnitude_percent)
    optimized, _ = perturbator.optimize_perturbation(
        data_after_removal,
        original_data,
        error_type=error_type,
        n_attempts=n_attempts
    )
    return optimized


def optimize_for_all_metrics(
    data_after_removal: ScatterplotData,
    original_data: ScatterplotData,
    n_attempts: int = 20
) -> Dict[str, ScatterplotData]:
    """
    Optimize for all error types separately.
    
    Args:
        data_after_removal: Dataset after removal
        original_data: Original reference
        n_attempts: Attempts per error type
    
    Returns:
        Dictionary mapping error type names to optimized datasets
    """
    perturbator = Perturbator()
    results = {}
    
    for error_type in [ErrorType.STATISTICAL, ErrorType.TOPOLOGICAL, ErrorType.DENSITY]:
        optimized, _ = perturbator.optimize_perturbation(
            data_after_removal,
            original_data,
            error_type=error_type,
            n_attempts=n_attempts
        )
        results[error_type.name] = optimized
    
    return results
