"""
Point Selector Module

Provides intelligent point selection strategies for dataset modification.
Supports random, distance-based, FPS, and error-minimization approaches.
"""

import numpy as np
from typing import List, Tuple, Optional, Union
from sklearn.metrics import pairwise_distances
from scatterplot_data import ScatterplotData
from error_metrics import ErrorMetrics
from error_type import ErrorType
from selection_strategy import SelectionStrategy


class PointSelector:
    """
    Point selection strategies for dataset modification.
    
    Implements various strategies for selecting which points to remove,
    from simple random selection to sophisticated error-minimizing approaches.
    
    Attributes:
        error_calculator (ErrorMetrics): For evaluating candidate removals
        random_seed (int, optional): Seed for reproducibility
    
    Usage:
        selector = PointSelector(seed=42)
        indices = selector.select_points_to_remove(
            current_data,
            original_data,
            strategy=SelectionStrategy.OPTIMAL,
            error_type=ErrorType.STATISTICAL,
            count=5
        )
    """
    
    def __init__(self, random_seed: Optional[int] = None):
        """
        Initialize point selector.
        
        Args:
            random_seed: Random seed for reproducibility (optional)
        """
        self.error_calculator = ErrorMetrics()
        self.random_seed = random_seed
        if random_seed is not None:
            np.random.seed(random_seed)
    
    def select_points_to_remove(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        strategy: SelectionStrategy,
        count: int = 1,
        error_type: ErrorType = ErrorType.STATISTICAL,
        k: int = 5,
        grid_size: Tuple[int, int] = (10, 10)
    ) -> List[int]:
        """
        Select points to remove using specified strategy.
        
        Args:
            current_data: Current state of the dataset
            original_data: Original reference dataset
            strategy: Selection strategy to use
            count: Number of points to remove
            error_type: Error metric to minimize (for optimization strategies)
            k: Number of candidates for TOP_K strategies
            grid_size: Grid size for density calculations
        
        Returns:
            List of indices of points to remove
        
        Raises:
            ValueError: If count > number of points or invalid parameters
        """
        if count <= 0:
            raise ValueError("Count must be positive")
        
        n_points = current_data.n_points
        if count > n_points:
            raise ValueError(f"Cannot remove {count} points from {n_points} points")
        
        # FPS_BASED uses batch selection for efficiency
        if strategy == SelectionStrategy.FPS_BASED:
            return self._select_fps_based_batch(current_data, count)
        
        # Other strategies: Select points one at a time for better optimization
        selected_indices = []
        remaining_data = current_data
        
        for _ in range(count):
            # Get index in remaining data
            idx = self._select_single_point(
                remaining_data,
                original_data,
                strategy,
                error_type,
                k,
                grid_size
            )
            
            # Convert to original index
            remaining_indices = self._get_remaining_indices(
                current_data.n_points,
                selected_indices
            )
            original_idx = remaining_indices[idx]
            selected_indices.append(original_idx)
            
            # Update remaining data (remove the selected point)
            if len(selected_indices) < count:  # Don't recreate on last iteration
                remaining_points = np.delete(
                    remaining_data.current_points,
                    idx,
                    axis=0
                )
                remaining_data = ScatterplotData(remaining_points)
        
        return selected_indices
    
    def _select_single_point(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        strategy: SelectionStrategy,
        error_type: ErrorType,
        k: int,
        grid_size: Tuple[int, int]
    ) -> int:
        """
        Select a single point to remove.
        
        Args:
            current_data: Current dataset state
            original_data: Original reference dataset
            strategy: Selection strategy
            error_type: Error metric to minimize
            k: Number of candidates for TOP_K
            grid_size: Grid size for density
        
        Returns:
            Index of point to remove (in current_data)
        """
        if strategy == SelectionStrategy.RANDOM:
            return self._select_random(current_data)
        
        elif strategy == SelectionStrategy.NEAREST:
            return self._select_nearest(current_data)
        
        elif strategy == SelectionStrategy.FARTHEST:
            return self._select_farthest(current_data)
        
        elif strategy == SelectionStrategy.TOP_K_NEAREST:
            return self._select_top_k_nearest(
                current_data, original_data, k, error_type, grid_size
            )
        
        elif strategy == SelectionStrategy.TOP_K_FARTHEST:
            return self._select_top_k_farthest(
                current_data, original_data, k, error_type, grid_size
            )
        
        elif strategy == SelectionStrategy.OPTIMAL:
            return self._select_optimal(
                current_data, original_data, error_type, grid_size
            )
        
        elif strategy == SelectionStrategy.FPS_BASED:
            return self._select_fps_based(current_data)
        
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
    
    # ==================== Basic Strategies ====================
    
    def _select_random(self, data: ScatterplotData) -> int:
        """
        Randomly select a point.
        
        Args:
            data: Dataset to select from
        
        Returns:
            Random point index
        """
        return np.random.randint(0, data.n_points)
    
    def _select_nearest(self, data: ScatterplotData) -> int:
        """
        Select point nearest to centroid.
        
        Args:
            data: Dataset to select from
        
        Returns:
            Index of nearest point
        """
        centroid = self._compute_centroid(data)
        distances = self._compute_distances_to_point(data, centroid)
        return int(np.argmin(distances))
    
    def _select_farthest(self, data: ScatterplotData) -> int:
        """
        Select point farthest from centroid.
        
        Args:
            data: Dataset to select from
        
        Returns:
            Index of farthest point
        """
        centroid = self._compute_centroid(data)
        distances = self._compute_distances_to_point(data, centroid)
        return int(np.argmax(distances))
    
    def _select_fps_based_batch(
        self,
        data: ScatterplotData,
        count: int
    ) -> List[int]:
        """
        Select points to remove using Farthest Point Sampling (batch mode).
        
        Uses FPS to identify the most diverse subset of points to KEEP,
        then returns the complement (points to remove).
        
        This is more efficient than iterative selection and matches the
        original FPS algorithm semantics.
        
        Args:
            data: Current dataset
            count: Number of points to remove
            
        Returns:
            List of indices of points to REMOVE
        """
        n_points = data.n_points
        n_to_keep = n_points - count
        
        if n_to_keep <= 0:
            # Remove all points
            return list(range(n_points))
        
        # Use FPS to select the most diverse points to KEEP
        keep_indices = self._farthest_point_sampling(data.current_points, n_to_keep)
        
        # Return the complement (points to REMOVE)
        all_indices = set(range(n_points))
        remove_indices = list(all_indices - set(keep_indices))
        
        return remove_indices
    
    def _select_fps_based(self, data: ScatterplotData) -> int:
        """
        Select point to remove using Farthest Point Sampling logic.
        
        FPS identifies diverse points to KEEP. We remove the others.
        For each removal, we use FPS to identify the most diverse subset
        (size = current_size - 1), then randomly pick one point NOT in that subset.
        
        Args:
            data: Current dataset
            
        Returns:
            Index of point to remove
        """
        n_points = data.n_points
        
        if n_points <= 1:
            return 0
        
        # Use FPS to select the (n-1) most diverse points to KEEP
        k_to_keep = n_points - 1
        keep_indices = self._farthest_point_sampling(data.current_points, k_to_keep)
        
        # Find points NOT in the keep set (removal candidates)
        all_indices = set(range(n_points))
        remove_candidates = list(all_indices - set(keep_indices))
        
        if len(remove_candidates) == 0:
            # Shouldn't happen, but fall back to random
            return np.random.randint(0, n_points)
        
        # Return the first (or only) removal candidate
        # (With k=n-1, there should be exactly 1)
        return remove_candidates[0]
    
    def _farthest_point_sampling(self, points: np.ndarray, k: int) -> List[int]:
        """
        Farthest Point Sampling - select k diverse points.
        
        Greedy algorithm that iteratively selects points that are
        farthest from all previously selected points.
        
        Algorithm:
        1. Start with random point
        2. For each iteration:
           - Compute min distance from each point to nearest selected point
           - Select point with maximum such distance
           - Update distance matrix
        
        Args:
            points: Array of shape (n, d) where n = num points, d = dimensions
            k: Number of points to select
            
        Returns:
            List of k selected indices (points to KEEP)
        """
        n_points = len(points)
        
        if k >= n_points:
            return list(range(n_points))
        
        if k <= 0:
            return []
        
        # Start with random point
        selected = [np.random.choice(n_points)]
        
        # Distance from all points to first selected point
        distances = pairwise_distances(points, points[selected])
        
        # Iteratively select farthest points
        for _ in range(1, k):
            # Find point with maximum minimum distance to any selected point
            next_index = np.argmax(np.min(distances, axis=1))
            
            selected.append(next_index)
            
            # Update distances to include new point
            distances = np.minimum(distances, pairwise_distances(points, [points[next_index]]))
        
        return selected
    
    # ==================== Optimization-Based Strategies ====================
    
    def _select_top_k_nearest(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        k: int,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> int:
        """
        Select best point among k nearest to centroid.
        
        Args:
            current_data: Current dataset
            original_data: Original reference
            k: Number of candidates
            error_type: Error metric to minimize
            grid_size: Grid size for density
        
        Returns:
            Index of best point among k nearest
        """
        centroid = self._compute_centroid(current_data)
        distances = self._compute_distances_to_point(current_data, centroid)
        
        # Get k nearest indices
        k_actual = min(k, current_data.n_points)
        nearest_indices = np.argpartition(distances, k_actual - 1)[:k_actual]
        
        # Find best among k nearest
        return self._find_best_candidate(
            current_data, original_data, nearest_indices, error_type, grid_size
        )
    
    def _select_top_k_farthest(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        k: int,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> int:
        """
        Select best point among k farthest from centroid.
        
        Args:
            current_data: Current dataset
            original_data: Original reference
            k: Number of candidates
            error_type: Error metric to minimize
            grid_size: Grid size for density
        
        Returns:
            Index of best point among k farthest
        """
        centroid = self._compute_centroid(current_data)
        distances = self._compute_distances_to_point(current_data, centroid)
        
        # Get k farthest indices
        k_actual = min(k, current_data.n_points)
        farthest_indices = np.argpartition(distances, -k_actual)[-k_actual:]
        
        # Find best among k farthest
        return self._find_best_candidate(
            current_data, original_data, farthest_indices, error_type, grid_size
        )
    
    def _select_optimal(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> int:
        """
        Select optimal point via exhaustive search.
        
        Tests removing each point and selects the one minimizing error.
        
        Args:
            current_data: Current dataset
            original_data: Original reference
            error_type: Error metric to minimize
            grid_size: Grid size for density
        
        Returns:
            Index of optimal point to remove
        """
        all_indices = np.arange(current_data.n_points)
        return self._find_best_candidate(
            current_data, original_data, all_indices, error_type, grid_size
        )
    
    # ==================== Helper Methods ====================
    
    def _find_best_candidate(
        self,
        current_data: ScatterplotData,
        original_data: ScatterplotData,
        candidate_indices: np.ndarray,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> int:
        """
        Find best candidate by minimizing specified error.
        
        Args:
            current_data: Current dataset
            original_data: Original reference
            candidate_indices: Indices to evaluate
            error_type: Error metric to minimize
            grid_size: Grid size for density
        
        Returns:
            Index of best candidate
        """
        best_idx = None
        best_error = float('inf')
        
        points = current_data.current_points
        
        for idx in candidate_indices:
            # Create temporary dataset without this point
            temp_points = np.delete(points, idx, axis=0)
            temp_data = ScatterplotData(temp_points)
            
            # Calculate error
            error = self._calculate_error(
                temp_data, original_data, error_type, grid_size
            )
            
            # Update best if this is better
            if error < best_error:
                best_error = error
                best_idx = idx
        
        return int(best_idx)
    
    def _calculate_error(
        self,
        candidate_data: ScatterplotData,
        original_data: ScatterplotData,
        error_type: ErrorType,
        grid_size: Tuple[int, int]
    ) -> float:
        """
        Calculate error for a candidate removal.
        
        Args:
            candidate_data: Dataset with point removed
            original_data: Original reference
            error_type: Error metric to calculate
            grid_size: Grid size for density
        
        Returns:
            Error value (lower is better)
        """
        if error_type == ErrorType.STATISTICAL:
            # Use compare_datasets which handles ScatterplotData objects
            errors = self.error_calculator.compare_datasets(
                original_data, candidate_data, use_current=True
            )
            return self.error_calculator.normalize_statistical_error(errors)
        
        elif error_type == ErrorType.TOPOLOGICAL:
            errors = self.error_calculator.compare_datasets_with_topology(
                original_data, candidate_data, use_current=True
            )
            return self.error_calculator.normalize_topological_error(errors)
        
        elif error_type == ErrorType.DENSITY:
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
    
    def _compute_centroid(self, data: ScatterplotData) -> np.ndarray:
        """
        Compute centroid of dataset.
        
        Args:
            data: Dataset
        
        Returns:
            Centroid coordinates [x, y]
        """
        points = data.current_points
        return np.mean(points, axis=0)
    
    def _compute_distances_to_point(
        self,
        data: ScatterplotData,
        target_point: np.ndarray
    ) -> np.ndarray:
        """
        Compute Euclidean distances from all points to a target.
        
        Args:
            data: Dataset
            target_point: Target point [x, y]
        
        Returns:
            Array of distances
        """
        points = data.current_points
        differences = points - target_point
        distances = np.sqrt(np.sum(differences**2, axis=1))
        return distances
    
    def _get_remaining_indices(
        self,
        total_count: int,
        removed_indices: List[int]
    ) -> np.ndarray:
        """
        Get indices of remaining points.
        
        Args:
            total_count: Total number of points originally
            removed_indices: Indices already removed
        
        Returns:
            Array of remaining indices
        """
        all_indices = np.arange(total_count)
        remaining = np.setdiff1d(all_indices, removed_indices)
        return remaining


# ==================== Convenience Functions ====================

def select_points_random(
    data: ScatterplotData,
    count: int,
    seed: Optional[int] = None
) -> List[int]:
    """
    Quick random selection.
    
    Args:
        data: Dataset
        count: Number of points
        seed: Random seed
    
    Returns:
        Selected indices
    """
    selector = PointSelector(random_seed=seed)
    return selector.select_points_to_remove(
        data, data, SelectionStrategy.RANDOM, count
    )


def select_points_optimal(
    current_data: ScatterplotData,
    original_data: ScatterplotData,
    count: int,
    error_type: ErrorType = ErrorType.STATISTICAL
) -> List[int]:
    """
    Quick optimal selection.
    
    Args:
        current_data: Current dataset
        original_data: Original reference
        count: Number of points
        error_type: Error to minimize
    
    Returns:
        Optimal indices
    """
    selector = PointSelector()
    return selector.select_points_to_remove(
        current_data, original_data,
        SelectionStrategy.OPTIMAL, count, error_type
    )
