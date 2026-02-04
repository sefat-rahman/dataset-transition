"""
Point Removal Methods

Implements three removal strategies:
1. FPS (Farthest Point Sampling) - Keep diverse points
2. Anti-FPS - Remove clustered points, keep outliers
3. Random - Randomly remove points
"""

import numpy as np
from sklearn.neighbors import NearestNeighbors
from point_manipulator import PointManipulator


class FPSRemover(PointManipulator):
    """
    Farthest Point Sampling removal.
    
    At each step, REMOVE the point that is closest to other remaining points.
    This keeps diverse, well-separated points.
    """
    
    def __init__(self, dataset_name: str, target_fraction: float, random_seed: int = 42):
        super().__init__(
            dataset_name=dataset_name,
            target_fraction=target_fraction,
            method_name="FPS",
            operation_type="Removal",
            random_seed=random_seed
        )
        # Start with all points
        self.current_indices = list(range(self.n_original))
    
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """Remove one point using FPS strategy - remove point closest to others."""
        if len(current_points) <= 1:
            return current_points
        
        # Find nearest neighbor distance for each point
        nbrs = NearestNeighbors(n_neighbors=2).fit(current_points)  # k=2 to get nearest neighbor
        distances, indices = nbrs.kneighbors(current_points)
        
        # distances[:, 0] is self (distance 0)
        # distances[:, 1] is nearest neighbor distance
        nearest_neighbor_distances = distances[:, 1]
        
        # Find point with MINIMUM distance to its nearest neighbor
        # This is the point closest to others - we remove it to maximize diversity
        idx_to_remove = np.argmin(nearest_neighbor_distances)
        
        # Remove from current indices
        self.current_indices.pop(idx_to_remove)
        
        # Return remaining points
        return self.original_points[self.current_indices].copy()


class AntiFPSRemover(PointManipulator):
    """
    Anti-FPS removal (opposite of FPS).
    
    At each step, REMOVE the point closest to other points.
    Keep outliers, remove clustered points.
    """
    
    def __init__(self, dataset_name: str, target_fraction: float, random_seed: int = 42):
        super().__init__(
            dataset_name=dataset_name,
            target_fraction=target_fraction,
            method_name="ANTI_FPS",
            operation_type="Removal",
            random_seed=random_seed
        )
        self.current_indices = list(range(self.n_original))
    
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """Remove one point - the one closest to its nearest neighbor."""
        if len(current_points) <= 1:
            return current_points
        
        # Find nearest neighbor distance for each point
        nbrs = NearestNeighbors(n_neighbors=2).fit(current_points)  # k=2 to get nearest neighbor (excluding self)
        distances, indices = nbrs.kneighbors(current_points)
        
        # distances[:, 0] is self (distance 0)
        # distances[:, 1] is nearest neighbor distance
        nearest_neighbor_distances = distances[:, 1]
        
        # Find point with MINIMUM distance to its nearest neighbor
        idx_to_remove = np.argmin(nearest_neighbor_distances)
        
        # Remove from current indices
        actual_idx = self.current_indices.pop(idx_to_remove)
        
        # Return remaining points
        return self.original_points[self.current_indices].copy()


class RandomRemover(PointManipulator):
    """
    Random removal.
    
    At each step, randomly select and remove one point.
    """
    
    def __init__(self, dataset_name: str, target_fraction: float, random_seed: int = 42):
        super().__init__(
            dataset_name=dataset_name,
            target_fraction=target_fraction,
            method_name="RANDOM",
            operation_type="Removal",
            random_seed=random_seed
        )
        self.current_indices = list(range(self.n_original))
    
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """Remove one random point."""
        if len(current_points) <= 1:
            return current_points
        
        # Randomly select index to remove
        idx_to_remove = np.random.randint(0, len(self.current_indices))
        
        # Remove from current indices
        self.current_indices.pop(idx_to_remove)
        
        # Return remaining points
        return self.original_points[self.current_indices].copy()
