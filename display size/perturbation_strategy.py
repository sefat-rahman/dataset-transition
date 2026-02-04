"""
Perturbation Strategy Enumeration

Defines different strategies for perturbing points in a dataset.
Used by the Perturbator class to determine how to apply modifications.
"""

from enum import Enum, auto


class PerturbationStrategy(Enum):
    """
    Enumeration of point perturbation strategies for dataset modification.
    
    Strategies:
        RANDOM: Apply random perturbations in all directions
        DIRECTIONAL: Apply perturbations in specific direction (future)
        GRADIENT: Apply gradient-based perturbations (future)
        ANNEALING: Apply simulated annealing perturbations (future)
    
    Usage:
        strategy = PerturbationStrategy.RANDOM
        if strategy == PerturbationStrategy.RANDOM:
            # Apply random perturbations
    """
    
    RANDOM = auto()          # Random perturbations in all directions
    # Future strategies (extensible):
    # DIRECTIONAL = auto()   # Perturbations in specific direction
    # GRADIENT = auto()      # Gradient-based optimization
    # ANNEALING = auto()     # Simulated annealing approach
    
    def __str__(self):
        """String representation for display."""
        return self.name
    
    def requires_direction(self):
        """
        Check if this strategy requires a direction vector.
        
        Returns:
            bool: True if strategy needs direction parameter
        """
        return False  # RANDOM doesn't need direction
        # Future: DIRECTIONAL would return True
    
    def is_stochastic(self):
        """
        Check if this strategy has random components.
        
        Returns:
            bool: True if strategy involves randomness
        """
        return self == PerturbationStrategy.RANDOM


def get_all_strategies():
    """
    Get all perturbation strategies.
    
    Returns:
        list: All PerturbationStrategy values
    """
    return list(PerturbationStrategy)


def get_implemented_strategies():
    """
    Get currently implemented perturbation strategies.
    
    Returns:
        list: Currently implemented strategies
    """
    return [PerturbationStrategy.RANDOM]  # Expand as new strategies added
