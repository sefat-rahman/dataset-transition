"""
VISUALIZATION GUIDE
===================

How to use the comprehensive TDA privacy visualization for your own applications.

The visualization creates a 3x5 grid showing:
- Row 1: Original data (scatter, persistence diagram, density map)
- Row 2: Perturbed data (scatter, persistence diagram, density map)  
- Row 3: Comparison (overlay with arrows, statistics, displacement analysis)
"""

import numpy as np
from tda_privacy.visualization import QuickPlotter
from tda_privacy.analysis import TopologyAnalyzer, StatisticsAnalyzer, DensityAnalyzer
from tda_privacy.core import DataLoader


# ============================================================================
# EXAMPLE 1: Simplest Use Case (Just Two Datasets)
# ============================================================================

def visualize_two_datasets(original_csv: str, perturbed_csv: str, output_title: str = "TDA Comparison"):
    """
    Compare two CSV datasets with comprehensive visualization.
    
    Args:
        original_csv: Path to original dataset CSV file
        perturbed_csv: Path to perturbed dataset CSV file
        output_title: Title for the visualization
    """
    # Load data
    loader = DataLoader()
    original_df = loader.load_csv(original_csv)
    perturbed_df = loader.load_csv(perturbed_csv)
    
    original_data = original_df.values
    perturbed_data = perturbed_df.values
    
    # Initialize analyzers
    topology_analyzer = TopologyAnalyzer(max_homology_dimension=1)
    stats_analyzer = StatisticsAnalyzer()
    density_analyzer = DensityAnalyzer(grid_size=50)
    
    # Calculate all properties
    original_stats = stats_analyzer.calculate_statistics(original_data)
    perturbed_stats = stats_analyzer.calculate_statistics(perturbed_data)
    
    original_diagram = topology_analyzer.compute_persistence(original_data)
    perturbed_diagram = topology_analyzer.compute_persistence(perturbed_data)
    
    original_density = density_analyzer.compute_density(original_data, original_data)
    perturbed_density = density_analyzer.compute_density(perturbed_data, original_data)
    
    # Create comprehensive visualization
    plotter = QuickPlotter()
    plotter.plot_comprehensive_comparison(
        original_data=original_data,
        perturbed_data=perturbed_data,
        original_stats=original_stats,
        perturbed_stats=perturbed_stats,
        original_diagram=original_diagram,
        perturbed_diagram=perturbed_diagram,
        original_density=original_density,
        perturbed_density=perturbed_density,
        title=output_title,
        dataset_filename=original_csv  # Will save as <dataset_name>.png
    )
    
    print(f"✓ Visualization saved to result/{output_title}.png")


# ============================================================================
# EXAMPLE 2: From NumPy Arrays (If You Already Have Data in Memory)
# ============================================================================

def visualize_numpy_arrays(original_data: np.ndarray, perturbed_data: np.ndarray, 
                          output_name: str = "comparison"):
    """
    Compare two NumPy arrays with comprehensive visualization.
    
    Args:
        original_data: Original data (N x 2 array)
        perturbed_data: Perturbed data (N x 2 array)
        output_name: Output filename prefix
    """
    # Initialize analyzers
    topology_analyzer = TopologyAnalyzer(max_homology_dimension=1)
    stats_analyzer = StatisticsAnalyzer()
    density_analyzer = DensityAnalyzer(grid_size=50)
    
    # Calculate all properties
    original_stats = stats_analyzer.calculate_statistics(original_data)
    perturbed_stats = stats_analyzer.calculate_statistics(perturbed_data)
    
    original_diagram = topology_analyzer.compute_persistence(original_data)
    perturbed_diagram = topology_analyzer.compute_persistence(perturbed_data)
    
    original_density = density_analyzer.compute_density(original_data, original_data)
    perturbed_density = density_analyzer.compute_density(perturbed_data, original_data)
    
    # Create comprehensive visualization
    plotter = QuickPlotter()
    plotter.plot_comprehensive_comparison(
        original_data=original_data,
        perturbed_data=perturbed_data,
        original_stats=original_stats,
        perturbed_stats=perturbed_stats,
        original_diagram=original_diagram,
        perturbed_diagram=perturbed_diagram,
        original_density=original_density,
        perturbed_density=perturbed_density,
        title=f"TDA Analysis: {output_name}",
        dataset_filename=f"{output_name}.csv"  # Will save as result/<output_name>.png
    )


# ============================================================================
# EXAMPLE 3: Step-by-Step (If You Want More Control)
# ============================================================================

def visualize_step_by_step(original_data: np.ndarray, perturbed_data: np.ndarray):
    """
    Step-by-step visualization with full control over each component.
    """
    
    # STEP 1: Calculate statistics
    stats_analyzer = StatisticsAnalyzer()
    original_stats = stats_analyzer.calculate_statistics(original_data)
    perturbed_stats = stats_analyzer.calculate_statistics(perturbed_data)
    
    print("Statistical Properties:")
    print(f"  Original: Mean=({original_stats.x_mean:.2f}, {original_stats.y_mean:.2f}), "
          f"Corr={original_stats.correlation:.3f}")
    print(f"  Perturbed: Mean=({perturbed_stats.x_mean:.2f}, {perturbed_stats.y_mean:.2f}), "
          f"Corr={perturbed_stats.correlation:.3f}")
    
    # STEP 2: Calculate topological features (persistence diagrams)
    topology_analyzer = TopologyAnalyzer(max_homology_dimension=1)
    original_diagram = topology_analyzer.compute_persistence(original_data)
    perturbed_diagram = topology_analyzer.compute_persistence(perturbed_data)
    
    print(f"\nTopological Features:")
    print(f"  Original: H0={len(original_diagram.h0)}, H1={len(original_diagram.h1)}")
    print(f"  Perturbed: H0={len(perturbed_diagram.h0)}, H1={len(perturbed_diagram.h1)}")
    
    # STEP 3: Calculate density maps
    density_analyzer = DensityAnalyzer(grid_size=50)
    original_density = density_analyzer.compute_density(original_data, original_data)
    perturbed_density = density_analyzer.compute_density(perturbed_data, original_data)
    
    print(f"\nDensity Maps:")
    print(f"  Original: Sum={np.sum(original_density):.1f}")
    print(f"  Perturbed: Sum={np.sum(perturbed_density):.1f}")
    
    # STEP 4: Calculate displacement
    displacements = np.linalg.norm(perturbed_data - original_data, axis=1)
    print(f"\nDisplacement:")
    print(f"  Mean={np.mean(displacements):.4f}, Max={np.max(displacements):.4f}")
    
    # STEP 5: Create visualization
    plotter = QuickPlotter()
    plotter.plot_comprehensive_comparison(
        original_data=original_data,
        perturbed_data=perturbed_data,
        original_stats=original_stats,
        perturbed_stats=perturbed_stats,
        original_diagram=original_diagram,
        perturbed_diagram=perturbed_diagram,
        original_density=original_density,
        perturbed_density=perturbed_density,
        title="Step-by-Step TDA Analysis"
    )


# ============================================================================
# EXAMPLE 4: Quick Visualization Without All Components
# ============================================================================

def quick_scatter_comparison(original_data: np.ndarray, perturbed_data: np.ndarray):
    """
    Just a simple scatter plot comparison if you don't need full analysis.
    """
    plotter = QuickPlotter()
    plotter.plot_data_comparison(
        original_data=original_data,
        perturbed_data=perturbed_data,
        title="Quick Data Comparison"
    )


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

if __name__ == "__main__":
    
    # Example 1: Compare two CSV files
    print("Example 1: CSV files")
    visualize_two_datasets(
        original_csv="data/circle.csv",
        perturbed_csv="results/displacement_5.0%/statistical.csv",
        output_title="Circle 5% Displacement Analysis"
    )
    
    # Example 2: Create synthetic data and compare
    print("\nExample 2: Synthetic data")
    # Create a circle
    theta = np.linspace(0, 2*np.pi, 100)
    original = np.column_stack([np.cos(theta), np.sin(theta)])
    
    # Add noise to create "perturbed" version
    noise = np.random.randn(100, 2) * 0.1
    perturbed = original + noise
    
    visualize_numpy_arrays(original, perturbed, output_name="synthetic_circle")
    
    # Example 3: Load from results directory
    print("\nExample 3: From existing results")
    from tda_privacy.core import DataLoader
    
    loader = DataLoader()
    
    # Load original
    original_df = loader.load_csv("data/dino.csv")
    original_data = original_df.values
    
    # Load perturbed from results
    perturbed_df = loader.load_csv("results/displacement_10.0%/topological.csv")
    perturbed_data = perturbed_df.values
    
    visualize_numpy_arrays(original_data, perturbed_data, output_name="dino_10pct")
    
    print("\n✓ All examples completed!")
    print("  Check the 'result/' folder for saved visualizations")


# ============================================================================
# KEY COMPONENTS REFERENCE
# ============================================================================

"""
KEY COMPONENTS:

1. QuickPlotter.plot_comprehensive_comparison()
   - Main visualization function
   - Creates 3x5 grid with all analyses
   - Automatically saves to result/ folder
   
2. Required inputs:
   - original_data: np.ndarray (N x 2)
   - perturbed_data: np.ndarray (N x 2)
   - original_stats: StatisticalProperties object
   - perturbed_stats: StatisticalProperties object
   - original_diagram: PersistentDiagram object
   - perturbed_diagram: PersistentDiagram object
   - original_density: np.ndarray (grid_size x grid_size)
   - perturbed_density: np.ndarray (grid_size x grid_size)
   
3. Analyzers needed:
   - TopologyAnalyzer: Computes persistence diagrams (H0, H1 cycles)
   - StatisticsAnalyzer: Computes mean, std, correlation
   - DensityAnalyzer: Computes 2D histogram density map
   
4. Output:
   - Saves PNG to result/<dataset_name>.png
   - High resolution (300 DPI)
   - Size: 20x15 inches

VISUALIZATION GRID LAYOUT:

Row 1 (Original):
  [Scatter Plot] [Persistence Diagram] [Density Heatmap] 

Row 2 (Perturbed):
  [Scatter Plot] [Persistence Diagram] [Density Heatmap]

Row 3 (Comparison):
  [Overlay + Arrows spanning 3 cols] [Stats Text] [Displacement Text]

CUSTOMIZATION:

- Change grid_size (default 50) for density resolution
- Change max_homology_dimension (default 1) for higher homology groups
- Modify colors in quick_plots.py lines 380-420
- Adjust arrow density in line 502 (step = n_points // 50)
"""
