"""
ErrorMetrics: Calculate error metrics between datasets.

This class computes statistical and topological errors to measure how much 
a transformed dataset differs from the original.
"""

import numpy as np
from typing import Dict, Optional, Tuple
from scatterplot_data import ScatterplotData
from ripser import ripser
from persim import bottleneck, wasserstein


class ErrorMetrics:
    """
    Calculate various error metrics between original and current datasets.
    
    Includes both statistical errors and topological errors using persistent
    homology (H0 and H1).
    """
    
    def __init__(self, original_stats: Optional[Dict] = None):
        """
        Initialize error calculator.
        
        Args:
            original_stats: Optional dictionary of original statistics to compare against.
                          If not provided, will need to pass to calculate methods.
        """
        self.original_stats = original_stats
    
    @staticmethod
    def calculate_statistical_errors(stats1: Dict, stats2: Dict) -> Dict[str, float]:
        """
        Calculate absolute differences in statistical properties.
        
        Args:
            stats1: Dictionary with keys: mean_x, mean_y, std_x, std_y, correlation
            stats2: Dictionary with same keys as stats1
            
        Returns:
            Dictionary containing:
                - error_mean_x: Absolute difference in mean_x
                - error_mean_y: Absolute difference in mean_y
                - error_std_x: Absolute difference in std_x
                - error_std_y: Absolute difference in std_y
                - error_correlation: Absolute difference in correlation
        """
        return {
            'error_mean_x': abs(stats1['mean_x'] - stats2['mean_x']),
            'error_mean_y': abs(stats1['mean_y'] - stats2['mean_y']),
            'error_std_x': abs(stats1['std_x'] - stats2['std_x']),
            'error_std_y': abs(stats1['std_y'] - stats2['std_y']),
            'error_correlation': abs(stats1['correlation'] - stats2['correlation'])
        }
    
    @staticmethod
    def calculate_relative_statistical_errors(stats1: Dict, stats2: Dict) -> Dict[str, float]:
        """
        Calculate relative (percentage) differences in statistical properties.
        
        Args:
            stats1: Dictionary with keys: mean_x, mean_y, std_x, std_y, correlation
            stats2: Dictionary with same keys as stats1
            
        Returns:
            Dictionary containing relative errors (as fractions, not percentages)
        """
        def relative_error(val1, val2):
            """Calculate relative error, handling division by zero."""
            if abs(val1) < 1e-10:  # Avoid division by very small numbers
                return abs(val2) if abs(val2) > 1e-10 else 0.0
            return abs(val1 - val2) / abs(val1)
        
        return {
            'rel_error_mean_x': relative_error(stats1['mean_x'], stats2['mean_x']),
            'rel_error_mean_y': relative_error(stats1['mean_y'], stats2['mean_y']),
            'rel_error_std_x': relative_error(stats1['std_x'], stats2['std_x']),
            'rel_error_std_y': relative_error(stats1['std_y'], stats2['std_y']),
            'rel_error_correlation': relative_error(stats1['correlation'], stats2['correlation'])
        }
    
    @staticmethod
    def normalize_statistical_error(errors: Dict[str, float], 
                                    original_stats: Optional[Dict] = None) -> float:
        """
        Calculate a single normalized statistical error score.
        
        Uses a weighted combination of statistical errors, normalized by the
        original data's scale to make the metric interpretable.
        
        Args:
            errors: Dictionary from calculate_statistical_errors()
            original_stats: Optional original statistics for normalization
            
        Returns:
            Single normalized error score (lower is better)
        """
        # Extract individual errors
        err_mean_x = errors['error_mean_x']
        err_mean_y = errors['error_mean_y']
        err_std_x = errors['error_std_x']
        err_std_y = errors['error_std_y']
        err_corr = errors['error_correlation']
        
        # If original stats provided, normalize by data scale
        if original_stats is not None:
            # Normalize mean errors by standard deviation (measure in "sigma" units)
            if original_stats['std_x'] > 0:
                err_mean_x /= original_stats['std_x']
            if original_stats['std_y'] > 0:
                err_mean_y /= original_stats['std_y']
            
            # Normalize std errors by their own values
            if original_stats['std_x'] > 0:
                err_std_x /= original_stats['std_x']
            if original_stats['std_y'] > 0:
                err_std_y /= original_stats['std_y']
        
        # Correlation error is already in [0, 2] range
        
        # Weighted average (can be tuned)
        # Equal weights for now: mean, std, and correlation
        weights = {
            'mean': 1.0,    # Combined mean error
            'std': 1.0,     # Combined std error
            'corr': 1.0     # Correlation error
        }
        
        mean_error = (err_mean_x + err_mean_y) / 2
        std_error = (err_std_x + err_std_y) / 2
        
        total_weight = sum(weights.values())
        normalized_error = (
            weights['mean'] * mean_error +
            weights['std'] * std_error +
            weights['corr'] * err_corr
        ) / total_weight
        
        return float(normalized_error)
    
    def calculate_all_errors(self, current_stats: Dict, 
                            original_stats: Optional[Dict] = None) -> Dict:
        """
        Calculate all error metrics in one call.
        
        Args:
            current_stats: Statistics from current/transformed data
            original_stats: Statistics from original data (uses self.original_stats if not provided)
            
        Returns:
            Dictionary containing:
                - Individual statistical errors (error_mean_x, etc.)
                - Relative errors (rel_error_mean_x, etc.)
                - Normalized total error (normalized_error)
        """
        if original_stats is None:
            if self.original_stats is None:
                raise ValueError("Must provide original_stats either in __init__ or to this method")
            original_stats = self.original_stats
        
        # Calculate absolute errors
        abs_errors = self.calculate_statistical_errors(original_stats, current_stats)
        
        # Calculate relative errors
        rel_errors = self.calculate_relative_statistical_errors(original_stats, current_stats)
        
        # Calculate normalized error score
        normalized = self.normalize_statistical_error(abs_errors, original_stats)
        
        # Combine all into single result dictionary
        result = {**abs_errors, **rel_errors, 'normalized_error': normalized}
        
        return result
    
    def compare_datasets(self, data1: ScatterplotData, data2: ScatterplotData,
                        use_current: bool = True) -> Dict:
        """
        Convenience method to compare two ScatterplotData objects.
        
        Args:
            data1: First dataset (typically original)
            data2: Second dataset (typically transformed)
            use_current: Whether to use current_points (True) or original_points (False)
            
        Returns:
            Dictionary of all error metrics
        """
        stats1 = data1.get_stats(use_current=use_current)
        stats2 = data2.get_stats(use_current=use_current)
        
        return self.calculate_all_errors(stats2, stats1)
    
    @staticmethod
    def format_error_summary(errors: Dict, precision: int = 4) -> str:
        """
        Format error metrics as a readable string.
        
        Args:
            errors: Dictionary from calculate_all_errors()
            precision: Number of decimal places
            
        Returns:
            Formatted string summary
        """
        lines = [
            "Statistical Error Summary:",
            "-" * 40,
            f"Mean X Error:        {errors['error_mean_x']:.{precision}f}",
            f"Mean Y Error:        {errors['error_mean_y']:.{precision}f}",
            f"Std X Error:         {errors['error_std_x']:.{precision}f}",
            f"Std Y Error:         {errors['error_std_y']:.{precision}f}",
            f"Correlation Error:   {errors['error_correlation']:.{precision}f}",
            "-" * 40,
            f"Normalized Error:    {errors['normalized_error']:.{precision}f}"
        ]
        return "\n".join(lines)
    
    # ========================================================================
    # TOPOLOGICAL ERROR METHODS (Phase 2)
    # ========================================================================
    
    @staticmethod
    def compute_persistence_diagram(points: np.ndarray, 
                                   maxdim: int = 1) -> Dict[str, np.ndarray]:
        """
        Compute persistence diagram for a point cloud using Ripser.
        
        Args:
            points: Nx2 numpy array of point coordinates
            maxdim: Maximum homology dimension to compute (0=connected components, 
                   1=loops/holes, 2=voids, etc.)
            
        Returns:
            Dictionary with keys 'H0', 'H1', etc. containing persistence diagrams.
            Each diagram is an Mx2 array where rows are [birth, death] pairs.
        """
        if len(points) == 0:
            return {'H0': np.array([]), 'H1': np.array([])}
        
        if len(points) == 1:
            # Single point - only one connected component that never dies
            return {'H0': np.array([[0, np.inf]]), 'H1': np.array([])}
        
        # Compute persistence using Ripser
        result = ripser(points, maxdim=maxdim)
        diagrams = result['dgms']
        
        # Package as dictionary
        pd_dict = {}
        for i in range(min(maxdim + 1, len(diagrams))):
            pd_dict[f'H{i}'] = diagrams[i]
        
        return pd_dict
    
    @staticmethod
    def bottleneck_distance(dgm1: np.ndarray, dgm2: np.ndarray) -> float:
        """
        Compute bottleneck distance between two persistence diagrams.
        
        The bottleneck distance is the minimum value δ such that there exists
        a matching between points in the two diagrams where each point moves
        at most δ (in L∞ norm).
        
        Args:
            dgm1: Mx2 array of [birth, death] pairs
            dgm2: Nx2 array of [birth, death] pairs
            
        Returns:
            Bottleneck distance (float)
        """
        # Handle empty diagrams
        if len(dgm1) == 0 and len(dgm2) == 0:
            return 0.0
        
        # Remove infinite death times for bottleneck calculation
        # (keep only finite bars)
        dgm1_finite = dgm1[np.isfinite(dgm1).all(axis=1)]
        dgm2_finite = dgm2[np.isfinite(dgm2).all(axis=1)]
        
        if len(dgm1_finite) == 0 and len(dgm2_finite) == 0:
            return 0.0
        
        try:
            dist = bottleneck(dgm1_finite, dgm2_finite)
            return float(dist)
        except Exception as e:
            # If computation fails, return a large value
            print(f"Warning: Bottleneck distance computation failed: {e}")
            return 0.0
    
    @staticmethod
    def wasserstein_distance(dgm1: np.ndarray, dgm2: np.ndarray, 
                            order: int = 1) -> float:
        """
        Compute Wasserstein distance between two persistence diagrams.
        
        The Wasserstein distance (also called Earth Mover's distance) measures
        the minimum cost of transforming one diagram into another, where the
        cost is the sum of distances points need to move.
        
        Args:
            dgm1: Mx2 array of [birth, death] pairs
            dgm2: Nx2 array of [birth, death] pairs
            order: Order of Wasserstein distance (default: 1)
            
        Returns:
            Wasserstein distance (float)
        """
        # Handle empty diagrams
        if len(dgm1) == 0 and len(dgm2) == 0:
            return 0.0
        
        # Remove infinite death times
        dgm1_finite = dgm1[np.isfinite(dgm1).all(axis=1)]
        dgm2_finite = dgm2[np.isfinite(dgm2).all(axis=1)]
        
        if len(dgm1_finite) == 0 and len(dgm2_finite) == 0:
            return 0.0
        
        try:
            # persim.wasserstein doesn't take 'order' parameter, it's always order 1
            dist = wasserstein(dgm1_finite, dgm2_finite)
            return float(dist)
        except Exception as e:
            # If computation fails, return 0
            print(f"Warning: Wasserstein distance computation failed: {e}")
            return 0.0
    
    @staticmethod
    def calculate_topological_errors(points1: np.ndarray, 
                                    points2: np.ndarray,
                                    maxdim: int = 1) -> Dict[str, float]:
        """
        Calculate topological errors between two point clouds.
        
        Computes persistence diagrams for both point clouds and calculates
        bottleneck and Wasserstein distances for each homology dimension.
        
        Args:
            points1: First point cloud (Nx2 array)
            points2: Second point cloud (Mx2 array)
            maxdim: Maximum homology dimension (default: 1 for H0 and H1)
            
        Returns:
            Dictionary containing:
                - 'bottleneck_H0': Bottleneck distance for H0
                - 'bottleneck_H1': Bottleneck distance for H1
                - 'wasserstein_H0': Wasserstein distance for H0
                - 'wasserstein_H1': Wasserstein distance for H1
                - 'dgm1': Persistence diagrams for points1
                - 'dgm2': Persistence diagrams for points2
        """
        # Compute persistence diagrams
        dgm1 = ErrorMetrics.compute_persistence_diagram(points1, maxdim=maxdim)
        dgm2 = ErrorMetrics.compute_persistence_diagram(points2, maxdim=maxdim)
        
        errors = {
            'dgm1': dgm1,
            'dgm2': dgm2
        }
        
        # Calculate distances for each homology dimension
        for dim in range(maxdim + 1):
            key = f'H{dim}'
            if key in dgm1 and key in dgm2:
                # Bottleneck distance
                bn_dist = ErrorMetrics.bottleneck_distance(dgm1[key], dgm2[key])
                errors[f'bottleneck_{key}'] = bn_dist
                
                # Wasserstein distance
                ws_dist = ErrorMetrics.wasserstein_distance(dgm1[key], dgm2[key])
                errors[f'wasserstein_{key}'] = ws_dist
        
        return errors
    
    @staticmethod
    def normalize_topological_error(topo_errors: Dict[str, float],
                                   data_scale: Optional[float] = None) -> float:
        """
        Calculate a single normalized topological error score.
        
        Combines bottleneck and Wasserstein distances for H0 and H1 with
        equal weighting by default.
        
        Args:
            topo_errors: Dictionary from calculate_topological_errors()
            data_scale: Optional scale factor for normalization (e.g., std of data)
            
        Returns:
            Single normalized topological error score
        """
        # Extract relevant distances (ignore 'dgm1' and 'dgm2' keys)
        distances = []
        
        for key in ['bottleneck_H0', 'bottleneck_H1', 'wasserstein_H0', 'wasserstein_H1']:
            if key in topo_errors:
                distances.append(topo_errors[key])
        
        if not distances:
            return 0.0
        
        # Simple average (equal weights)
        # Could use weighted average if some metrics are more important
        avg_distance = np.mean(distances)
        
        # Normalize by data scale if provided
        if data_scale is not None and data_scale > 0:
            avg_distance /= data_scale
        
        return float(avg_distance)
    
    @staticmethod
    def calculate_combined_error(stat_errors: Dict[str, float],
                                topo_errors: Dict[str, float],
                                stat_weight: float = 0.5,
                                topo_weight: float = 0.5) -> float:
        """
        Combine statistical and topological errors into a single metric.
        
        Args:
            stat_errors: Dictionary from calculate_statistical_errors()
            topo_errors: Dictionary from calculate_topological_errors()
            stat_weight: Weight for statistical error (default: 0.5)
            topo_weight: Weight for topological error (default: 0.5)
            
        Returns:
            Combined error score
        """
        # Get normalized scores
        stat_score = stat_errors.get('normalized_error', 0.0)
        
        # Calculate topological score
        topo_score = ErrorMetrics.normalize_topological_error(topo_errors)
        
        # Weighted combination
        combined = stat_weight * stat_score + topo_weight * topo_score
        
        return float(combined)
    
    def compare_datasets_with_topology(self, 
                                       data1: ScatterplotData, 
                                       data2: ScatterplotData,
                                       use_current: bool = True,
                                       maxdim: int = 1) -> Dict:
        """
        Comprehensive comparison including both statistical and topological errors.
        
        Args:
            data1: First dataset (typically original)
            data2: Second dataset (typically transformed)
            use_current: Whether to use current_points (True) or original_points (False)
            maxdim: Maximum homology dimension
            
        Returns:
            Dictionary containing all error metrics (statistical + topological)
        """
        # Get points
        points1 = data1.current_points if use_current else data1.original_points
        points2 = data2.current_points if use_current else data2.original_points
        
        # Statistical errors
        stats1 = data1.get_stats(use_current=use_current)
        stats2 = data2.get_stats(use_current=use_current)
        stat_errors = self.calculate_all_errors(stats2, stats1)
        
        # Topological errors
        topo_errors = self.calculate_topological_errors(points1, points2, maxdim=maxdim)
        
        # Calculate data scale for normalization
        data_scale = np.std(points1)
        topo_score = self.normalize_topological_error(topo_errors, data_scale)
        
        # Combine all metrics
        combined_error = self.calculate_combined_error(
            stat_errors, topo_errors,
            stat_weight=0.5, topo_weight=0.5
        )
        
        # Merge all results
        result = {
            **stat_errors,
            **topo_errors,
            'topological_error': topo_score,
            'combined_error': combined_error
        }
        
        return result
    
    @staticmethod
    def format_topological_summary(errors: Dict, precision: int = 4) -> str:
        """
        Format topological error metrics as a readable string.
        
        Args:
            errors: Dictionary from calculate_topological_errors() or 
                   compare_datasets_with_topology()
            precision: Number of decimal places
            
        Returns:
            Formatted string summary
        """
        lines = [
            "Topological Error Summary:",
            "-" * 40
        ]
        
        # H0 errors
        if 'bottleneck_H0' in errors:
            lines.append(f"H0 Bottleneck:       {errors['bottleneck_H0']:.{precision}f}")
        if 'wasserstein_H0' in errors:
            lines.append(f"H0 Wasserstein:      {errors['wasserstein_H0']:.{precision}f}")
        
        # H1 errors
        if 'bottleneck_H1' in errors:
            lines.append(f"H1 Bottleneck:       {errors['bottleneck_H1']:.{precision}f}")
        if 'wasserstein_H1' in errors:
            lines.append(f"H1 Wasserstein:      {errors['wasserstein_H1']:.{precision}f}")
        
        lines.append("-" * 40)
        
        # Overall scores
        if 'topological_error' in errors:
            lines.append(f"Topological Score:   {errors['topological_error']:.{precision}f}")
        if 'combined_error' in errors:
            lines.append(f"Combined Score:      {errors['combined_error']:.{precision}f}")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_complete_summary(errors: Dict, precision: int = 4) -> str:
        """
        Format both statistical and topological errors.
        
        Args:
            errors: Dictionary from compare_datasets_with_topology()
            precision: Number of decimal places
            
        Returns:
            Formatted string summary of all errors
        """
        # Check what type of errors we have
        has_stats = 'error_mean_x' in errors
        has_topo = 'bottleneck_H0' in errors or 'bottleneck_H1' in errors
        has_density = 'density_l2_error' in errors
        
        lines = []
        
        if has_stats:
            lines.append(ErrorMetrics.format_error_summary(errors, precision))
        
        if has_topo:
            if lines:
                lines.append("")  # Empty line separator
            lines.append(ErrorMetrics.format_topological_summary(errors, precision))
        
        if has_density:
            if lines:
                lines.append("")  # Empty line separator
            lines.append(ErrorMetrics.format_density_summary(errors, precision))
        
        return "\n".join(lines)
    
    # ========================================================================
    # DENSITY ERROR METHODS (Phase 3)
    # ========================================================================
    
    @staticmethod
    def compute_density_grid(points: np.ndarray,
                            grid_size: Tuple[int, int] = (10, 10),
                            bounds: Optional[Tuple[float, float, float, float]] = None,
                            normalize: bool = True) -> Tuple[np.ndarray, Tuple]:
        """
        Compute grid-based density estimation.
        
        Divides the space into a grid and counts points in each cell.
        
        Args:
            points: Nx2 numpy array of point coordinates
            grid_size: Tuple of (n_cols, n_rows) for grid dimensions
            bounds: Optional (x_min, x_max, y_min, y_max). If None, computed from points
            normalize: Whether to normalize densities to sum to 1
            
        Returns:
            Tuple of:
                - density_grid: 2D array of densities (n_rows x n_cols)
                - grid_info: Dict with 'bounds', 'grid_size', 'bin_edges_x', 'bin_edges_y'
        """
        if len(points) == 0:
            return np.zeros(grid_size[::-1]), {
                'bounds': (0, 1, 0, 1),
                'grid_size': grid_size,
                'bin_edges_x': np.linspace(0, 1, grid_size[0] + 1),
                'bin_edges_y': np.linspace(0, 1, grid_size[1] + 1)
            }
        
        # Determine bounds
        if bounds is None:
            x_min, y_min = points.min(axis=0)
            x_max, y_max = points.max(axis=0)
            
            # Add small padding to include boundary points
            x_range = x_max - x_min
            y_range = y_max - y_min
            if x_range == 0:
                x_range = 1
            if y_range == 0:
                y_range = 1
            
            x_min -= x_range * 0.01
            x_max += x_range * 0.01
            y_min -= y_range * 0.01
            y_max += y_range * 0.01
            
            bounds = (x_min, x_max, y_min, y_max)
        
        x_min, x_max, y_min, y_max = bounds
        
        # Create bin edges
        bin_edges_x = np.linspace(x_min, x_max, grid_size[0] + 1)
        bin_edges_y = np.linspace(y_min, y_max, grid_size[1] + 1)
        
        # Compute 2D histogram
        density_grid, _, _ = np.histogram2d(
            points[:, 0], points[:, 1],
            bins=[bin_edges_x, bin_edges_y]
        )
        
        # Transpose to match (rows, cols) convention for images
        density_grid = density_grid.T
        
        # Normalize if requested
        if normalize and density_grid.sum() > 0:
            density_grid = density_grid / density_grid.sum()
        
        grid_info = {
            'bounds': bounds,
            'grid_size': grid_size,
            'bin_edges_x': bin_edges_x,
            'bin_edges_y': bin_edges_y
        }
        
        return density_grid, grid_info
    
    @staticmethod
    def density_l2_distance(density1: np.ndarray, density2: np.ndarray) -> float:
        """
        Compute L2 (Euclidean) distance between two density grids.
        
        Args:
            density1: 2D density grid
            density2: 2D density grid (must have same shape as density1)
            
        Returns:
            L2 distance between density grids
        """
        if density1.shape != density2.shape:
            raise ValueError(f"Density grids must have same shape: {density1.shape} vs {density2.shape}")
        
        # Flatten and compute L2 norm of difference
        diff = density1.flatten() - density2.flatten()
        l2_dist = np.linalg.norm(diff)
        
        return float(l2_dist)
    
    @staticmethod
    def density_kl_divergence(density1: np.ndarray, density2: np.ndarray,
                             epsilon: float = 1e-10) -> float:
        """
        Compute Kullback-Leibler divergence from density1 to density2.
        
        KL(P||Q) measures how much information is lost when Q is used to
        approximate P.
        
        Args:
            density1: 2D density grid (P)
            density2: 2D density grid (Q)
            epsilon: Small value to avoid log(0)
            
        Returns:
            KL divergence
        """
        if density1.shape != density2.shape:
            raise ValueError(f"Density grids must have same shape")
        
        # Flatten arrays
        p = density1.flatten() + epsilon
        q = density2.flatten() + epsilon
        
        # Normalize
        p = p / p.sum()
        q = q / q.sum()
        
        # Compute KL divergence
        kl = np.sum(p * np.log(p / q))
        
        return float(kl)
    
    @staticmethod
    def density_jensen_shannon_distance(density1: np.ndarray, density2: np.ndarray) -> float:
        """
        Compute Jensen-Shannon distance (symmetric version of KL divergence).
        
        This is the square root of JS divergence, making it a proper metric.
        
        Args:
            density1: 2D density grid
            density2: 2D density grid
            
        Returns:
            Jensen-Shannon distance
        """
        if density1.shape != density2.shape:
            raise ValueError(f"Density grids must have same shape")
        
        # Compute mixture distribution
        m = 0.5 * (density1 + density2)
        
        # Compute JS divergence
        js_div = 0.5 * ErrorMetrics.density_kl_divergence(density1, m) + \
                 0.5 * ErrorMetrics.density_kl_divergence(density2, m)
        
        # Return square root (proper distance)
        js_dist = np.sqrt(js_div)
        
        return float(js_dist)
    
    @staticmethod
    def calculate_density_errors(points1: np.ndarray,
                                 points2: np.ndarray,
                                 grid_size: Tuple[int, int] = (10, 10),
                                 use_common_bounds: bool = True) -> Dict:
        """
        Calculate density-based errors between two point clouds.
        
        Args:
            points1: First point cloud (Nx2 array)
            points2: Second point cloud (Mx2 array)
            grid_size: Grid dimensions (n_cols, n_rows)
            use_common_bounds: Whether to use common bounds for both densities
            
        Returns:
            Dictionary containing:
                - 'density1': Density grid for points1
                - 'density2': Density grid for points2
                - 'grid_info': Grid information (bounds, bin edges)
                - 'density_l2_error': L2 distance between densities
                - 'density_kl_divergence': KL divergence
                - 'density_js_distance': Jensen-Shannon distance
        """
        # Determine common bounds if requested
        if use_common_bounds and len(points1) > 0 and len(points2) > 0:
            all_points = np.vstack([points1, points2])
            x_min, y_min = all_points.min(axis=0)
            x_max, y_max = all_points.max(axis=0)
            
            # Add padding
            x_range = x_max - x_min if x_max > x_min else 1
            y_range = y_max - y_min if y_max > y_min else 1
            
            x_min -= x_range * 0.05
            x_max += x_range * 0.05
            y_min -= y_range * 0.05
            y_max += y_range * 0.05
            
            bounds = (x_min, x_max, y_min, y_max)
        else:
            bounds = None
        
        # Compute density grids
        density1, grid_info1 = ErrorMetrics.compute_density_grid(
            points1, grid_size=grid_size, bounds=bounds, normalize=True
        )
        density2, grid_info2 = ErrorMetrics.compute_density_grid(
            points2, grid_size=grid_size, bounds=bounds, normalize=True
        )
        
        # Calculate distances
        l2_dist = ErrorMetrics.density_l2_distance(density1, density2)
        kl_div = ErrorMetrics.density_kl_divergence(density1, density2)
        js_dist = ErrorMetrics.density_jensen_shannon_distance(density1, density2)
        
        return {
            'density1': density1,
            'density2': density2,
            'grid_info': grid_info1,
            'density_l2_error': l2_dist,
            'density_kl_divergence': kl_div,
            'density_js_distance': js_dist
        }
    
    @staticmethod
    def normalize_density_error(density_errors: Dict) -> float:
        """
        Calculate a single normalized density error score.
        
        Uses Jensen-Shannon distance as it's bounded and symmetric.
        
        Args:
            density_errors: Dictionary from calculate_density_errors()
            
        Returns:
            Normalized density error score
        """
        # JS distance is already in [0, 1] range (approximately)
        # For normalized grids, typical values are 0-0.7
        js_dist = density_errors.get('density_js_distance', 0.0)
        
        return float(js_dist)
    
    def compare_datasets_complete(self,
                                  data1: ScatterplotData,
                                  data2: ScatterplotData,
                                  use_current: bool = True,
                                  maxdim: int = 1,
                                  grid_size: Tuple[int, int] = (10, 10),
                                  stat_weight: float = 1.0,
                                  topo_weight: float = 1.0,
                                  density_weight: float = 1.0) -> Dict:
        """
        Complete comparison with statistical, topological, AND density errors.
        
        Args:
            data1: First dataset (typically original)
            data2: Second dataset (typically transformed)
            use_current: Whether to use current_points
            maxdim: Maximum homology dimension
            grid_size: Grid size for density computation
            stat_weight: Weight for statistical error
            topo_weight: Weight for topological error
            density_weight: Weight for density error
            
        Returns:
            Dictionary with all error metrics and combined score
        """
        # Get points
        points1 = data1.current_points if use_current else data1.original_points
        points2 = data2.current_points if use_current else data2.original_points
        
        # Statistical errors
        stats1 = data1.get_stats(use_current=use_current)
        stats2 = data2.get_stats(use_current=use_current)
        stat_errors = self.calculate_all_errors(stats2, stats1)
        
        # Topological errors
        topo_errors = self.calculate_topological_errors(points1, points2, maxdim=maxdim)
        data_scale = np.std(points1) if len(points1) > 0 else 1.0
        topo_score = self.normalize_topological_error(topo_errors, data_scale)
        
        # Density errors
        density_errors = self.calculate_density_errors(points1, points2, grid_size=grid_size)
        density_score = self.normalize_density_error(density_errors)
        
        # Combined score (weighted average)
        total_weight = stat_weight + topo_weight + density_weight
        combined_score = (
            stat_weight * stat_errors['normalized_error'] +
            topo_weight * topo_score +
            density_weight * density_score
        ) / total_weight
        
        # Merge all results
        result = {
            **stat_errors,
            **topo_errors,
            **density_errors,
            'topological_error': topo_score,
            'density_error': density_score,
            'combined_error_all': combined_score,
            'weights': {
                'statistical': stat_weight,
                'topological': topo_weight,
                'density': density_weight
            }
        }
        
        return result
    
    @staticmethod
    def format_density_summary(errors: Dict, precision: int = 4) -> str:
        """
        Format density error metrics as a readable string.
        
        Args:
            errors: Dictionary from calculate_density_errors() or compare_datasets_complete()
            precision: Number of decimal places
            
        Returns:
            Formatted string summary
        """
        lines = [
            "Density Error Summary:",
            "-" * 40
        ]
        
        if 'density_l2_error' in errors:
            lines.append(f"L2 Distance:         {errors['density_l2_error']:.{precision}f}")
        if 'density_kl_divergence' in errors:
            lines.append(f"KL Divergence:       {errors['density_kl_divergence']:.{precision}f}")
        if 'density_js_distance' in errors:
            lines.append(f"JS Distance:         {errors['density_js_distance']:.{precision}f}")
        
        lines.append("-" * 40)
        
        if 'density_error' in errors:
            lines.append(f"Density Score:       {errors['density_error']:.{precision}f}")
        if 'combined_error_all' in errors:
            lines.append(f"Combined (All):      {errors['combined_error_all']:.{precision}f}")
        
        return "\n".join(lines)
