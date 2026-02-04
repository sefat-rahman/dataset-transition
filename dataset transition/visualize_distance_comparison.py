"""
Visualize comparison of ideal, random matching, and perturbation distances.
Creates line charts showing all three distance types for each topological metric.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np

# Configure matplotlib
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

def load_random_matching_distances(csv_path):
    """
    Load random matching distances from CSV.
    
    Args:
        csv_path: Path to topological_distances.csv
    
    Returns:
        DataFrame with columns: frame, metric_actual, metric_ideal for all metrics
    """
    df = pd.read_csv(csv_path)
    return df


def load_perturbation_distances(base_dir, metric_name):
    """
    Load perturbation distances for a specific metric.
    
    Args:
        base_dir: Base directory containing topological results
        metric_name: Name of the metric (e.g., 'H0_bottleneck')
    
    Returns:
        DataFrame with columns: frame, ideal_target, perturbation_distance
    """
    csv_path = Path(base_dir) / metric_name / 'metrics' / 'topo_error.csv'
    df = pd.read_csv(csv_path)
    return df


def plot_distance_comparison(random_df, perturb_df, metric_name, output_path):
    """
    Create line chart comparing ideal, random, and perturbation distances.
    
    Args:
        random_df: DataFrame with random matching distances
        perturb_df: DataFrame with perturbation distances
        metric_name: Name of the metric (e.g., 'H0 Bottleneck')
        output_path: Path to save the plot
    """
    fig, ax = plt.subplots(1, 1, figsize=(12, 6))
    
    # Extract frame numbers
    frames = random_df['frame'].values
    
    # Get column names for this metric
    metric_key = metric_name.lower().replace(' ', '_')
    actual_col = metric_key  # e.g., 'h0_bottleneck'
    ideal_col = f'ideal_{metric_key}'  # e.g., 'ideal_h0_bottleneck'
    
    # Plot ideal distance (from random matching - both should have same ideal)
    ax.plot(frames, random_df[ideal_col], 
            color='black', linewidth=2, label='Ideal', linestyle='--')
    
    # Plot random matching actual distance
    ax.plot(frames, random_df[actual_col], 
            color='blue', linewidth=2, label='Random Matching', alpha=0.8)
    
    # Plot perturbation distance
    ax.plot(perturb_df['frame'], perturb_df['perturbed_distance'], 
            color='red', linewidth=2, label='Perturbation', alpha=0.8)
    
    # Formatting
    ax.set_xlabel('Frame', fontsize=14, fontweight='bold')
    ax.set_ylabel('Distance', fontsize=14, fontweight='bold')
    ax.set_title(f'{metric_name} - Distance Comparison', fontsize=16, fontweight='bold')
    ax.legend(fontsize=12, loc='best')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.tick_params(labelsize=11)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    plt.close('all')


def main():
    """Main function to generate all distance comparison plots."""
    print("="*70)
    print("Distance Comparison Visualization")
    print("="*70)
    print()
    
    # Paths
    random_csv = Path('Results/random_matching_result/topological_distances.csv')
    perturb_base_dir = Path('Results/dino_to_circle/topological')
    output_dir = Path('Results/random_matching_result/distance_comparison')
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}")
    print()
    
    # Check if random matching CSV exists
    if not random_csv.exists():
        print(f"ERROR: Random matching CSV not found at {random_csv}")
        return
    
    # Load random matching distances
    print(f"Loading random matching distances from {random_csv}...")
    random_df = load_random_matching_distances(random_csv)
    print(f"  Loaded {len(random_df)} frames")
    print()
    
    # Define metrics to process
    metrics = [
        ('H0_bottleneck', 'H0 Bottleneck'),
        ('H1_bottleneck', 'H1 Bottleneck'),
        ('H0_wasserstein', 'H0 Wasserstein'),
        ('H1_wasserstein', 'H1 Wasserstein')
    ]
    
    # Process each metric
    for metric_folder, metric_display in metrics:
        print(f"Processing {metric_display}...")
        
        # Load perturbation distances
        try:
            perturb_df = load_perturbation_distances(perturb_base_dir, metric_folder)
            print(f"  Loaded perturbation data: {len(perturb_df)} frames")
            
            # Create output path
            output_path = output_dir / f'{metric_folder}_comparison.png'
            
            # Create plot
            plot_distance_comparison(random_df, perturb_df, metric_display, output_path)
            print(f"  Saved plot to {output_path}")
            print()
            
        except Exception as e:
            print(f"  ERROR processing {metric_display}: {e}")
            print()
            continue
    
    print("="*70)
    print("DONE!")
    print("="*70)
    print()
    print(f"All plots saved to: {output_dir}")
    print()
    print("Generated plots:")
    for metric_folder, metric_display in metrics:
        plot_file = output_dir / f'{metric_folder}_comparison.png'
        if plot_file.exists():
            size_mb = plot_file.stat().st_size / (1024 * 1024)
            print(f"  - {plot_file.name} ({size_mb:.2f} MB)")


if __name__ == '__main__':
    main()
