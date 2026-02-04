"""
Visualize baseline interpolation frames vs perturbation frames.
Creates side-by-side comparison plots for each topological metric.
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
import gc


def load_frame_csv(csv_path):
    """
    Load a frame from CSV file.
    
    Args:
        csv_path: Path to CSV file
        
    Returns:
        Tuple of (x_coords, y_coords)
    """
    df = pd.read_csv(csv_path)
    # Handle different column naming conventions
    if 'x' in df.columns and 'y' in df.columns:
        return df['x'].values, df['y'].values
    elif len(df.columns) >= 2:
        # Assume first two numeric columns are x, y
        return df.iloc[:, -2].values, df.iloc[:, -1].values
    else:
        raise ValueError(f"Cannot find x, y columns in {csv_path}")


def plot_single_frame(frame_path, output_path, frame_number, title, color):
    """
    Create plot of a single frame.
    
    Args:
        frame_path: Path to frame CSV
        output_path: Path to save output image
        frame_number: Frame number for title
        title: Title for the plot
        color: Color for the scatter plot
    """
    # Load frame
    x, y = load_frame_csv(frame_path)
    
    # Create figure with single plot
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    fig.suptitle(f'Frame {frame_number} - {title}', fontsize=16)
    
    # Plot frame
    ax.scatter(x, y, alpha=0.6, s=50, c=color, edgecolors='none')
    
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect('equal')
    ax.set_xlabel('X', fontsize=12)
    ax.set_ylabel('Y', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close(fig)
    plt.close('all')
    gc.collect()


def plot_baseline_vs_perturbed(baseline_path, perturbed_path, output_path, frame_number, metric_name):
    """
    Create overlaid plot of baseline and perturbed frames on same axes.
    
    Args:
        baseline_path: Path to baseline frame CSV
        perturbed_path: Path to perturbed frame CSV
        output_path: Path to save output image
        frame_number: Frame number for title
        metric_name: Name of the metric for title
    """
    # Load frames
    baseline_x, baseline_y = load_frame_csv(baseline_path)
    perturbed_x, perturbed_y = load_frame_csv(perturbed_path)
    
    # Create figure with single plot
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    fig.suptitle(f'Frame {frame_number} - {metric_name}', fontsize=16)
    
    # Plot both on same axes with different colors
    ax.scatter(baseline_x, baseline_y, alpha=0.6, s=50, c='blue', label='Random Matching', edgecolors='none')
    ax.scatter(perturbed_x, perturbed_y, alpha=0.6, s=50, c='red', label='Perturbation', edgecolors='none')
    
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect('equal')
    ax.set_xlabel('X', fontsize=12)
    ax.set_ylabel('Y', fontsize=12)
    ax.legend(fontsize=11, loc='upper right')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    plt.close(fig)
    plt.close('all')
    gc.collect()


def process_metric(baseline_dir, perturbed_dir, output_dir, metric_name, n_frames=50):
    """
    Process all frames for a specific metric.
    Creates three types of visualizations:
    1. Random matching only (blue)
    2. Perturbation only (red)
    3. Combined overlay
    
    Args:
        baseline_dir: Directory containing baseline frames
        perturbed_dir: Directory containing perturbed frames
        output_dir: Directory to save comparison plots
        metric_name: Name of the metric
        n_frames: Number of frames to process
    """
    baseline_dir = Path(baseline_dir)
    perturbed_dir = Path(perturbed_dir)
    output_dir = Path(output_dir)
    
    # Create output directories
    output_dir.mkdir(parents=True, exist_ok=True)
    random_only_dir = output_dir / "random_only"
    perturb_only_dir = output_dir / "perturb_only"
    combined_dir = output_dir / "combined"
    
    random_only_dir.mkdir(exist_ok=True)
    perturb_only_dir.mkdir(exist_ok=True)
    combined_dir.mkdir(exist_ok=True)
    
    print(f"\nProcessing {metric_name}...")
    print(f"  Random matching dir: {baseline_dir}")
    print(f"  Perturbed dir: {perturbed_dir}")
    print(f"  Output dir: {output_dir}")
    
    # Check if directories exist
    if not baseline_dir.exists():
        print(f"  Error: Random matching directory not found!")
        return
    
    if not perturbed_dir.exists():
        print(f"  Error: Perturbed directory not found!")
        return
    
    # Process each frame
    success_count = 0
    for i in range(n_frames + 1):  # +1 to include frame 0 and frame 50
        # Try different naming patterns for random matching frames
        baseline_patterns = [
            f"frame_{i:03d}.csv",
            f"frame_{i:02d}.csv",
            f"frame_{i}.csv"
        ]
        
        baseline_path = None
        for pattern in baseline_patterns:
            test_path = baseline_dir / pattern
            if test_path.exists():
                baseline_path = test_path
                break
        
        if baseline_path is None:
            print(f"  Warning: Random matching frame {i} not found", end='\r')
            continue
        
        # Try different naming patterns for perturbed (use _perturb files)
        perturbed_patterns = [
            f"frame_{i:03d}_perturb.csv",
            f"frame_{i:02d}_perturb.csv",
            f"frame_{i}_perturb.csv",
            f"frame_{i:03d}.csv",
            f"frame_{i:02d}.csv",
            f"frame_{i}.csv"
        ]
        
        perturbed_path = None
        for pattern in perturbed_patterns:
            test_path = perturbed_dir / pattern
            if test_path.exists():
                perturbed_path = test_path
                break
        
        if perturbed_path is None:
            print(f"  Warning: Perturbed frame {i} not found", end='\r')
            continue
        
        # Create three types of plots
        try:
            # 1. Random matching only (blue)
            random_output = random_only_dir / f"frame_{i:03d}.png"
            plot_single_frame(
                baseline_path,
                random_output,
                i,
                f"Random Matching - {metric_name}",
                'blue'
            )
            
            # 2. Perturbation only (red)
            perturb_output = perturb_only_dir / f"frame_{i:03d}.png"
            plot_single_frame(
                perturbed_path,
                perturb_output,
                i,
                f"Perturbation - {metric_name}",
                'red'
            )
            
            # 3. Combined overlay
            combined_output = combined_dir / f"frame_{i:03d}.png"
            plot_baseline_vs_perturbed(
                baseline_path,
                perturbed_path,
                combined_output,
                i,
                metric_name
            )
            
            success_count += 1
            print(f"  Processed frame {i}/{n_frames}...", end='\r')
        except Exception as e:
            print(f"  Error processing frame {i}: {e}")
    
    print(f"  Successfully processed {success_count} frames")
    print(f"    - Random only: {random_only_dir}")
    print(f"    - Perturb only: {perturb_only_dir}")
    print(f"    - Combined: {combined_dir}")


def main():
    """Main pipeline for comparison visualization."""
    # Configuration
    perturbed_base_dir = Path("Results/dino_to_circle/topological")
    baseline_dir = Path("Results/random_matching_result/frames")
    
    # Define metrics and their directories
    metrics = [
        {
            'name': 'H0 Bottleneck',
            'perturbed_dir': perturbed_base_dir / "H0_bottleneck" / "frames_csv",
            'output_dir': Path("Results/random_matching_result/comparison_H0_bottleneck")
        },
        {
            'name': 'H1 Bottleneck',
            'perturbed_dir': perturbed_base_dir / "H1_bottleneck" / "frames_csv",
            'output_dir': Path("Results/random_matching_result/comparison_H1_bottleneck")
        },
        {
            'name': 'H0 Wasserstein',
            'perturbed_dir': perturbed_base_dir / "H0_wasserstein" / "frames_csv",
            'output_dir': Path("Results/random_matching_result/comparison_H0_wasserstein")
        },
        {
            'name': 'H1 Wasserstein',
            'perturbed_dir': perturbed_base_dir / "H1_wasserstein" / "frames_csv",
            'output_dir': Path("Results/random_matching_result/comparison_H1_wasserstein")
        }
    ]
    
    print("=" * 70)
    print("Random Matching vs Perturbed Frame Comparison")
    print("=" * 70)
    print(f"\nRandom Matching directory: {baseline_dir}")
    
    # Check if baseline directory exists
    if not baseline_dir.exists():
        print(f"\nError: Baseline directory not found at {baseline_dir}")
        print("Please check the path.")
        return
    
    # Process each metric
    for metric in metrics:
        process_metric(
            baseline_dir,
            metric['perturbed_dir'],
            metric['output_dir'],
            metric['name'],
            n_frames=50
        )
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)
    print("\nOutput directories:")
    for metric in metrics:
        print(f"  {metric['name']}: {metric['output_dir']}")


if __name__ == "__main__":
    main()
