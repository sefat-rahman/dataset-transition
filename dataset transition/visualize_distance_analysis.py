"""
Visualize actual vs ideal topological distances for random matching transition.
Compares the measured distances with the ideal linear progression.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np


def plot_distance_comparison(csv_path, output_dir):
    """
    Plot actual vs ideal distances for all metrics.
    
    Args:
        csv_path: Path to the topological distances CSV
        output_dir: Directory to save output plots
    """
    # Load data
    df = pd.read_csv(csv_path)
    
    # Create figure with 2x2 subplots
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Random Matching: Actual vs Ideal Topological Distances', fontsize=16, y=0.995)
    
    metrics = [
        ('h0_bottleneck', 'H0 Bottleneck Distance'),
        ('h0_wasserstein', 'H0 Wasserstein Distance'),
        ('h1_bottleneck', 'H1 Bottleneck Distance'),
        ('h1_wasserstein', 'H1 Wasserstein Distance')
    ]
    
    for ax, (metric, title) in zip(axes.flatten(), metrics):
        actual_col = metric
        ideal_col = f'ideal_{metric}'
        
        # Plot actual and ideal
        ax.plot(df['t'], df[actual_col], 'o-', label='Actual', color='steelblue', linewidth=2, markersize=4, alpha=0.7)
        ax.plot(df['t'], df[ideal_col], '--', label='Ideal (Linear)', color='orange', linewidth=2)
        
        # Calculate error
        error = np.abs(df[actual_col] - df[ideal_col])
        mean_error = error.mean()
        max_error = error.max()
        
        ax.set_xlabel('Transition Progress (t)', fontsize=11)
        ax.set_ylabel('Distance from Initial Frame', fontsize=11)
        ax.set_title(f'{title}\nMean Error: {mean_error:.4f}, Max Error: {max_error:.4f}', fontsize=12)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = output_dir / 'actual_vs_ideal_distances.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Distance comparison plot saved to {output_path}")
    plt.close()


def plot_error_analysis(csv_path, output_dir):
    """
    Plot error (deviation from ideal) for all metrics.
    
    Args:
        csv_path: Path to the topological distances CSV
        output_dir: Directory to save output plots
    """
    # Load data
    df = pd.read_csv(csv_path)
    
    # Create figure
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Random Matching: Error Analysis (Deviation from Ideal)', fontsize=16, y=0.995)
    
    metrics = [
        ('h0_bottleneck', 'H0 Bottleneck'),
        ('h0_wasserstein', 'H0 Wasserstein'),
        ('h1_bottleneck', 'H1 Bottleneck'),
        ('h1_wasserstein', 'H1 Wasserstein')
    ]
    
    for ax, (metric, title) in zip(axes.flatten(), metrics):
        actual_col = metric
        ideal_col = f'ideal_{metric}'
        
        # Calculate absolute and relative errors
        abs_error = np.abs(df[actual_col] - df[ideal_col])
        
        # Avoid division by zero for relative error
        ideal_values = df[ideal_col].replace(0, np.nan)
        rel_error = np.abs((df[actual_col] - df[ideal_col]) / ideal_values) * 100
        
        # Plot absolute error
        ax.plot(df['t'], abs_error, 'o-', color='crimson', linewidth=2, markersize=4, alpha=0.7)
        ax.axhline(y=abs_error.mean(), color='gray', linestyle='--', linewidth=1, alpha=0.7, label=f'Mean: {abs_error.mean():.4f}')
        
        ax.set_xlabel('Transition Progress (t)', fontsize=11)
        ax.set_ylabel('Absolute Error', fontsize=11)
        ax.set_title(f'{title}\nMAE: {abs_error.mean():.4f}, Max: {abs_error.max():.4f}', fontsize=12)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = output_dir / 'error_analysis.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Error analysis plot saved to {output_path}")
    plt.close()


def plot_combined_metrics(csv_path, output_dir):
    """
    Plot all metrics on a single normalized plot.
    
    Args:
        csv_path: Path to the topological distances CSV
        output_dir: Directory to save output plots
    """
    # Load data
    df = pd.read_csv(csv_path)
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 6))
    fig.suptitle('Random Matching: All Metrics Comparison', fontsize=16)
    
    metrics = [
        ('h0_bottleneck', 'H0 Bottleneck', 'blue'),
        ('h0_wasserstein', 'H0 Wasserstein', 'green'),
        ('h1_bottleneck', 'H1 Bottleneck', 'red'),
        ('h1_wasserstein', 'H1 Wasserstein', 'purple')
    ]
    
    # Plot 1: Actual distances
    for metric, label, color in metrics:
        ax1.plot(df['t'], df[metric], 'o-', label=label, color=color, linewidth=2, markersize=3, alpha=0.7)
    
    ax1.set_xlabel('Transition Progress (t)', fontsize=12)
    ax1.set_ylabel('Distance from Initial Frame', fontsize=12)
    ax1.set_title('Actual Distances (All Metrics)', fontsize=13)
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Normalized distances (0-1 range)
    for metric, label, color in metrics:
        ideal_col = f'ideal_{metric}'
        max_dist = df[ideal_col].max()
        if max_dist > 0:
            normalized = df[metric] / max_dist
            ax2.plot(df['t'], normalized, 'o-', label=label, color=color, linewidth=2, markersize=3, alpha=0.7)
    
    # Plot ideal line
    ax2.plot(df['t'], df['t'], '--', label='Ideal (Linear)', color='black', linewidth=2, alpha=0.5)
    
    ax2.set_xlabel('Transition Progress (t)', fontsize=12)
    ax2.set_ylabel('Normalized Distance (0-1)', fontsize=12)
    ax2.set_title('Normalized Distances (vs Ideal)', fontsize=13)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = output_dir / 'combined_metrics.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Combined metrics plot saved to {output_path}")
    plt.close()


def print_summary_statistics(csv_path):
    """
    Print summary statistics for all metrics.
    
    Args:
        csv_path: Path to the topological distances CSV
    """
    df = pd.read_csv(csv_path)
    
    print("\n" + "=" * 70)
    print("SUMMARY STATISTICS")
    print("=" * 70)
    
    metrics = ['h0_bottleneck', 'h0_wasserstein', 'h1_bottleneck', 'h1_wasserstein']
    
    for metric in metrics:
        actual_col = metric
        ideal_col = f'ideal_{metric}'
        
        abs_error = np.abs(df[actual_col] - df[ideal_col])
        
        print(f"\n{metric.upper()}:")
        print(f"  Actual range:  {df[actual_col].min():.4f} - {df[actual_col].max():.4f}")
        print(f"  Ideal range:   {df[ideal_col].min():.4f} - {df[ideal_col].max():.4f}")
        print(f"  Mean abs error: {abs_error.mean():.4f}")
        print(f"  Max abs error:  {abs_error.max():.4f}")
        print(f"  Std abs error:  {abs_error.std():.4f}")


def main():
    """Main visualization pipeline."""
    # Configuration
    csv_path = Path("Results/random_matching_result/topological_distances.csv")
    output_dir = Path("Results/random_matching_result/visualizations")
    
    print("=" * 70)
    print("Random Matching Distance Analysis")
    print("=" * 70)
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if CSV exists
    if not csv_path.exists():
        print(f"Error: CSV file not found at {csv_path}")
        return
    
    print(f"\nLoading data from {csv_path}")
    
    # Create visualizations
    print("\n1. Creating actual vs ideal comparison plot...")
    plot_distance_comparison(csv_path, output_dir)
    
    print("\n2. Creating error analysis plot...")
    plot_error_analysis(csv_path, output_dir)
    
    print("\n3. Creating combined metrics plot...")
    plot_combined_metrics(csv_path, output_dir)
    
    # Print summary statistics
    print_summary_statistics(csv_path)
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)
    print(f"\nAll visualizations saved to: {output_dir}")
    print(f"  - actual_vs_ideal_distances.png: Comparison of actual and ideal distances")
    print(f"  - error_analysis.png: Deviation from ideal linear progression")
    print(f"  - combined_metrics.png: All metrics compared on same scale")


if __name__ == "__main__":
    main()
