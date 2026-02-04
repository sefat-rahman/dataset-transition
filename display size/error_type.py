"""
ErrorType: Enumeration for different types of error metrics.

This enum is used to specify which error metric to optimize for during
point transformations and animations.
"""

from enum import Enum, auto


class ErrorType(Enum):
    """
    Types of error metrics available in the system.
    
    Attributes:
        STATISTICAL: Statistical properties (mean, std, correlation)
        TOPOLOGICAL: Topological features (persistent homology, H0, H1)
        DENSITY: Spatial density distribution
        COMBINED: Weighted combination of all error types
    """
    STATISTICAL = auto()
    TOPOLOGICAL = auto()
    DENSITY = auto()
    COMBINED = auto()
    
    def __str__(self):
        """String representation."""
        return self.name.title()
    
    def __repr__(self):
        """Detailed representation."""
        return f"ErrorType.{self.name}"


# Convenience functions for common use cases
def get_error_types():
    """Get list of all error types."""
    return list(ErrorType)


def get_primary_error_types():
    """Get list of primary error types (exclude COMBINED)."""
    return [ErrorType.STATISTICAL, ErrorType.TOPOLOGICAL, ErrorType.DENSITY]
