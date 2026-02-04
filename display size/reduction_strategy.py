"""
Reduction strategies for point removal with display size reduction.
"""

from enum import Enum, auto


class ReductionStrategy(Enum):
    """
    Strategies for reducing points while shrinking display size.
    
    All strategies use FPS for initial point selection, then optionally
    apply perturbation to optimize different objectives.
    """
    
    # Strategy 1: FPS only - no optimization
    FPS_ONLY = auto()
    """
    Apply FPS to remove points. No perturbation.
    Just observe what happens to errors.
    """
    
    # Strategy 2: FPS + Topological optimization
    FPS_TOPO_OPT = auto()
    """
    Apply FPS to remove points, then use random perturbation
    to minimize topological error from the original frame.
    """
    
    # Strategy 3: FPS + Statistical optimization  
    FPS_STAT_OPT = auto()
    """
    Apply FPS to remove points, then use random perturbation
    to minimize statistical error from the original frame.
    """
    
    # Strategy 4: FPS + Final frame statistical optimization
    FPS_STAT_OPT_FINAL = auto()
    """
    Apply FPS to remove ALL points first, then ONLY at the final frame
    apply perturbation to minimize statistical error.
    No intermediate perturbations.
    """
    
    # Strategy 5: FPS + Final frame topological optimization
    FPS_TOPO_OPT_FINAL = auto()
    """
    Apply FPS to remove ALL points first, then ONLY at the final frame
    apply perturbation to minimize topological error.
    No intermediate perturbations.
    """
