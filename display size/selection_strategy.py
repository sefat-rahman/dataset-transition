"""
Selection Strategy Enumeration

Defines different strategies for selecting which points to remove from a dataset.
Used by the PointSelector class to determine removal approach.
"""

from enum import Enum, auto


class SelectionStrategy(Enum):
    """
    Enumeration of point selection strategies for dataset modification.
    
    Strategies:
        RANDOM: Randomly select point(s) to remove
        NEAREST: Remove nearest point(s) to dataset centroid
        FARTHEST: Remove farthest point(s) from dataset centroid
        TOP_K_NEAREST: Check top k nearest points, select one minimizing error
        TOP_K_FARTHEST: Check top k farthest points, select one minimizing error
        OPTIMAL: Check all points, select one minimizing error (exhaustive)
        FPS_BASED: Use Farthest Point Sampling to select diverse subset to KEEP, remove others
    
    Usage:
        strategy = SelectionStrategy.OPTIMAL
        if strategy == SelectionStrategy.OPTIMAL:
            # Use exhaustive search
    """
    
    RANDOM = auto()           # Random selection
    NEAREST = auto()          # Nearest to centroid
    FARTHEST = auto()         # Farthest from centroid
    TOP_K_NEAREST = auto()    # Best among k nearest
    TOP_K_FARTHEST = auto()   # Best among k farthest
    OPTIMAL = auto()          # Best among all points (exhaustive)
    FPS_BASED = auto()        # Farthest Point Sampling to keep diverse subset
    
    def __str__(self):
        """String representation for display."""
        return self.name
    
    def is_optimization_based(self):
        """
        Check if this strategy uses error minimization.
        
        Returns:
            bool: True if strategy evaluates errors to select points
        """
        return self in [
            SelectionStrategy.TOP_K_NEAREST,
            SelectionStrategy.TOP_K_FARTHEST,
            SelectionStrategy.OPTIMAL
        ]
    
    def requires_centroid(self):
        """
        Check if this strategy requires centroid calculation.
        
        Returns:
            bool: True if strategy uses distance to centroid
        """
        return self in [
            SelectionStrategy.NEAREST,
            SelectionStrategy.FARTHEST,
            SelectionStrategy.TOP_K_NEAREST,
            SelectionStrategy.TOP_K_FARTHEST
        ]


def get_all_strategies():
    """
    Get all selection strategies.
    
    Returns:
        list: All SelectionStrategy values
    """
    return list(SelectionStrategy)


def get_optimization_strategies():
    """
    Get strategies that use error minimization.
    
    Returns:
        list: Strategies that evaluate errors
    """
    return [s for s in SelectionStrategy if s.is_optimization_based()]


def get_simple_strategies():
    """
    Get strategies that don't use error minimization.
    
    Returns:
        list: Simple (non-optimization) strategies
    """
    return [s for s in SelectionStrategy if not s.is_optimization_based()]
