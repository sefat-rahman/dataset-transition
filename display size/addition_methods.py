"""
Point Addition Methods

Implements two addition strategies:
1. kNN Centroid - Add point at centroid of k nearest neighbors
2. Duplication - Duplicate existing points (perturb all at final stage)
"""

import numpy as np
from sklearn.neighbors import NearestNeighbors
from point_manipulator import PointManipulator


class kNNAdder(PointManipulator):
    """
    kNN Centroid addition.
    
    At each step:
    1. Randomly select an existing point
    2. Find its k nearest neighbors
    3. Add new point at centroid of neighbors
    """
    
    def __init__(
        self,
        dataset_name: str,
        target_fraction: float,
        k: int = 5,
        random_seed: int = 42
    ):
        super().__init__(
            dataset_name=dataset_name,
            target_fraction=target_fraction,
            method_name="kNN",
            operation_type="Addition",
            random_seed=random_seed
        )
        self.k = k
        print(f"k (neighbors): {k}")
    
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """Add one point using kNN centroid strategy."""
        n_current = len(current_points)
        
        # Randomly select a point
        selected_idx = np.random.randint(0, n_current)
        selected_point = current_points[selected_idx]
        
        # Find k nearest neighbors
        k_actual = min(self.k, n_current)
        nbrs = NearestNeighbors(n_neighbors=k_actual).fit(current_points)
        distances, indices = nbrs.kneighbors([selected_point])
        
        # Compute centroid of neighbors
        neighbor_points = current_points[indices[0]]
        new_point = np.mean(neighbor_points, axis=0)
        
        # Add new point to current points
        updated_points = np.vstack([current_points, new_point])
        
        return updated_points


class DuplicationAdder(PointManipulator):
    """
    Point duplication addition.
    
    At each step:
    1. Randomly select an existing point
    2. Duplicate it (add at exact same position)
    
    At final stage:
    - Perturb ALL points (not just duplicates)
    - This happens in optimize_final_frame()
    """
    
    def __init__(self, dataset_name: str, target_fraction: float, random_seed: int = 42):
        super().__init__(
            dataset_name=dataset_name,
            target_fraction=target_fraction,
            method_name="DUPLICATE",
            operation_type="Addition",
            random_seed=random_seed
        )
        print("Note: Duplicates will be perturbed at final optimization stage")
    
    def manipulate_step(self, current_points: np.ndarray, step: int) -> np.ndarray:
        """Add one point by duplicating an existing point."""
        n_current = len(current_points)
        
        # Randomly select a point to duplicate
        selected_idx = np.random.randint(0, n_current)
        selected_point = current_points[selected_idx]
        
        # Duplicate it (add at exact same position)
        new_point = selected_point.copy()
        
        # Add duplicate to current points
        updated_points = np.vstack([current_points, new_point])
        
        return updated_points
