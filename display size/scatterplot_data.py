"""
ScatterplotData: Core data management class for scatterplot animations.

This class handles loading, storing, and managing scatterplot data while
maintaining statistical properties.
"""

import numpy as np
import pandas as pd
from typing import Optional, Tuple
from pathlib import Path


class ScatterplotData:
    """
    Manages scatterplot data with immutable original state and mutable current state.
    
    Attributes:
        original_points: Immutable copy of the original dataset (N x 2 array)
        current_points: Current state of points that can be modified (M x 2 array)
    """
    
    def __init__(self, points: np.ndarray):
        """
        Initialize with a numpy array of points.
        
        Args:
            points: Nx2 numpy array where first column is x, second is y
        """
        if not isinstance(points, np.ndarray):
            points = np.array(points)
        
        if points.ndim != 2 or points.shape[1] != 2:
            raise ValueError("Points must be an Nx2 array with x and y columns")
        
        # Store original data immutably (copy to prevent external modification)
        self._original_points = points.copy()
        self._original_points.flags.writeable = False
        
        # Current state (mutable)
        self._current_points = points.copy()
    
    @classmethod
    def from_csv(cls, filepath: str, x_col: str = 'x', y_col: str = 'y') -> 'ScatterplotData':
        """
        Load dataset from CSV file.
        
        Args:
            filepath: Path to CSV file
            x_col: Name of column containing x values (default: 'x')
            y_col: Name of column containing y values (default: 'y')
            
        Returns:
            ScatterplotData instance
        """
        df = pd.read_csv(filepath)
        
        if x_col not in df.columns or y_col not in df.columns:
            raise ValueError(f"CSV must contain columns '{x_col}' and '{y_col}'")
        
        points = df[[x_col, y_col]].values
        return cls(points)
    
    @classmethod
    def from_dataframe(cls, df: pd.DataFrame, x_col: str = 'x', y_col: str = 'y') -> 'ScatterplotData':
        """
        Create from pandas DataFrame.
        
        Args:
            df: DataFrame containing the data
            x_col: Name of column containing x values
            y_col: Name of column containing y values
            
        Returns:
            ScatterplotData instance
        """
        if x_col not in df.columns or y_col not in df.columns:
            raise ValueError(f"DataFrame must contain columns '{x_col}' and '{y_col}'")
        
        points = df[[x_col, y_col]].values
        return cls(points)
    
    @property
    def original_points(self) -> np.ndarray:
        """Get immutable original points."""
        return self._original_points
    
    @property
    def current_points(self) -> np.ndarray:
        """Get current points (mutable)."""
        return self._current_points
    
    @current_points.setter
    def current_points(self, new_points: np.ndarray):
        """Set current points."""
        if not isinstance(new_points, np.ndarray):
            new_points = np.array(new_points)
        
        if new_points.ndim != 2 or new_points.shape[1] != 2:
            raise ValueError("Points must be an Nx2 array")
        
        self._current_points = new_points.copy()
    
    def reset_to_original(self):
        """Reset current points to original state."""
        self._current_points = self._original_points.copy()
    
    def get_stats(self, use_current: bool = True) -> dict:
        """
        Calculate statistical properties of the data.
        
        Args:
            use_current: If True, use current_points; if False, use original_points
            
        Returns:
            Dictionary containing statistical properties:
                - mean_x: Mean of x values
                - mean_y: Mean of y values
                - std_x: Standard deviation of x values
                - std_y: Standard deviation of y values
                - correlation: Pearson correlation coefficient between x and y
                - n_points: Number of points
        """
        points = self._current_points if use_current else self._original_points
        
        if len(points) == 0:
            return {
                'mean_x': 0.0,
                'mean_y': 0.0,
                'std_x': 0.0,
                'std_y': 0.0,
                'correlation': 0.0,
                'n_points': 0
            }
        
        x = points[:, 0]
        y = points[:, 1]
        
        # Calculate correlation (handle edge cases)
        if len(points) > 1 and np.std(x) > 0 and np.std(y) > 0:
            correlation = np.corrcoef(x, y)[0, 1]
        else:
            correlation = 0.0
        
        return {
            'mean_x': float(np.mean(x)),
            'mean_y': float(np.mean(y)),
            'std_x': float(np.std(x, ddof=1) if len(points) > 1 else 0.0),
            'std_y': float(np.std(y, ddof=1) if len(points) > 1 else 0.0),
            'correlation': float(correlation),
            'n_points': len(points)
        }
    
    @property
    def mean_x(self) -> float:
        """Mean of current x values."""
        return float(np.mean(self._current_points[:, 0]))
    
    @property
    def mean_y(self) -> float:
        """Mean of current y values."""
        return float(np.mean(self._current_points[:, 1]))
    
    @property
    def std_x(self) -> float:
        """Standard deviation of current x values."""
        n = len(self._current_points)
        return float(np.std(self._current_points[:, 0], ddof=1) if n > 1 else 0.0)
    
    @property
    def std_y(self) -> float:
        """Standard deviation of current y values."""
        n = len(self._current_points)
        return float(np.std(self._current_points[:, 1], ddof=1) if n > 1 else 0.0)
    
    @property
    def correlation(self) -> float:
        """Pearson correlation coefficient of current points."""
        if len(self._current_points) <= 1:
            return 0.0
        
        x = self._current_points[:, 0]
        y = self._current_points[:, 1]
        
        if np.std(x) == 0 or np.std(y) == 0:
            return 0.0
        
        return float(np.corrcoef(x, y)[0, 1])
    
    @property
    def n_points(self) -> int:
        """Number of current points."""
        return len(self._current_points)
    
    @property
    def n_original_points(self) -> int:
        """Number of original points."""
        return len(self._original_points)
    
    def get_bounds(self, use_current: bool = True, padding: float = 0.1) -> Tuple[float, float, float, float]:
        """
        Get bounding box for the data.
        
        Args:
            use_current: If True, use current_points; if False, use original_points
            padding: Fractional padding to add around bounds (default: 0.1 = 10%)
            
        Returns:
            Tuple of (x_min, x_max, y_min, y_max)
        """
        points = self._current_points if use_current else self._original_points
        
        if len(points) == 0:
            return (0, 1, 0, 1)
        
        x_min, y_min = points.min(axis=0)
        x_max, y_max = points.max(axis=0)
        
        # Add padding
        x_range = x_max - x_min
        y_range = y_max - y_min
        
        # Handle case where range is zero
        if x_range == 0:
            x_range = 1
        if y_range == 0:
            y_range = 1
        
        x_min -= x_range * padding
        x_max += x_range * padding
        y_min -= y_range * padding
        y_max += y_range * padding
        
        return (x_min, x_max, y_min, y_max)
    
    def __len__(self) -> int:
        """Return number of current points."""
        return len(self._current_points)
    
    def __repr__(self) -> str:
        """String representation."""
        return (f"ScatterplotData(n_current={self.n_points}, "
                f"n_original={self.n_original_points})")
