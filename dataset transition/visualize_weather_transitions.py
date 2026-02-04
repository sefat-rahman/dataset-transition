"""
Enhanced visualization script for weather year transitions.

Reads CSV frames from Results/weather_transitions/ and creates improved visualizations:
- Adaptive scaling based on data range
- Side-by-side comparison (interpolated vs perturbed)
- Statistical summary overlay for both frames
- Better formatting and labels

Usage:
    python visualize_weather_transitions.py <transition_folder>
    
Examples:
    python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007
    python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007 --output custom_viz
"""

import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, Dict
from tqdm import tqdm


def calculate_statistics(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calculate statistical features from a dataframe.
    
    Args:
        df: DataFrame with columns ['point_id', 'x', 'y']
    
    Returns:
        Dictionary with mean_x, mean_y, std_x, std_y, correlation
    """
    x = df['x'].values
    y = df['y'].values
    
    stats = {
        'mean_x': np.mean(x),
        'mean_y': np.mean(y),
        'std_x': np.std(x, ddof=1),
        'std_y': np.std(y, ddof=1),
        'correlation': np.corrcoef(x, y)[0, 1] if len(x) > 1 else 0.0
    }
    
    return stats


def get_global_bounds(transition_dir: Path) -> Tuple[float, float, float, float]:
    """
    Calculate global min/max bounds across all frames for consistent scaling.
    
    Args:
        transition_dir: Path to transition directory
    
    Returns:
        Tuple of (x_min, x_max, y_min, y_max)
    """
    perturbed_csv_dir = transition_dir / "perturbed" / "frames_csv"
    
    if not perturbed_csv_dir.exists():
        print(f"Error: CSV directory not found: {perturbed_csv_dir}")
        sys.exit(1)
    
    all_x = []
    all_y = []
    
    # Collect all x and y values from both interp and perturb frames
    for csv_file in perturbed_csv_dir.glob("frame_*_interp.csv"):
        df = pd.read_csv(csv_file)
        all_x.extend(df['x'].values)
        all_y.extend(df['y'].values)
    
    for csv_file in perturbed_csv_dir.glob("frame_*_perturb.csv"):
        df = pd.read_csv(csv_file)
        all_x.extend(df['x'].values)
        all_y.extend(df['y'].values)
    
    if not all_x:
        print("Error: No data found in CSV files")
        sys.exit(1)
    
    x_min, x_max = np.min(all_x), np.max(all_x)
    y_min, y_max = np.min(all_y), np.max(all_y)
    
    # Add 5% padding
    x_range = x_max - x_min
    y_range = y_max - y_min
    
    x_min -= 0.05 * x_range
    x_max += 0.05 * x_range
    y_min -= 0.05 * y_range
    y_max += 0.05 * y_range
    
    return x_min, x_max, y_min, y_max


def create_comparison_frame(interp_df: pd.DataFrame, perturb_df: pd.DataFrame,
                           frame_num: int, x_lim: Tuple[float, float],
                           y_lim: Tuple[float, float], 
                           transition_name: str) -> plt.Figure:
    """
    Create side-by-side comparison visualization with statistics.
    
    Args:
        interp_df: Interpolated frame data
        perturb_df: Perturbed frame data
        frame_num: Frame number
        x_lim: (x_min, x_max)
        y_lim: (y_min, y_max)
        transition_name: Name of transition (e.g., "2006_to_2007")
    
    Returns:
        matplotlib Figure
    """
    # Calculate statistics
    interp_stats = calculate_statistics(interp_df)
    perturb_stats = calculate_statistics(perturb_df)
    
    # Create figure with two subplots
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Common settings
    marker_size = 30
    alpha = 0.6
    
    # Left plot: Interpolated
    ax_interp = axes[0]
    ax_interp.scatter(interp_df['x'], interp_df['y'], 
                     s=marker_size, alpha=alpha, c='blue', edgecolors='navy', linewidth=0.5)
    ax_interp.set_xlim(x_lim)
    ax_interp.set_ylim(y_lim)
    ax_interp.set_xlabel('Temperature (°C)', fontsize=12, fontweight='bold')
    ax_interp.set_ylabel('Humidity', fontsize=12, fontweight='bold')
    ax_interp.set_title('Pure Interpolation', fontsize=14, fontweight='bold', color='blue')
    ax_interp.grid(True, alpha=0.3, linestyle='--')
    ax_interp.set_aspect('auto')
    
    # Add statistics text box for interpolated
    stats_text_interp = (
        f'n = {len(interp_df)}\n'
        f'μ(T) = {interp_stats["mean_x"]:.2f}\n'
        f'μ(H) = {interp_stats["mean_y"]:.3f}\n'
        f'σ(T) = {interp_stats["std_x"]:.2f}\n'
        f'σ(H) = {interp_stats["std_y"]:.3f}\n'
        f'r = {interp_stats["correlation"]:.3f}'
    )
    ax_interp.text(0.02, 0.98, stats_text_interp,
                  transform=ax_interp.transAxes,
                  fontsize=10, verticalalignment='top',
                  bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8),
                  family='monospace')
    
    # Right plot: Perturbed
    ax_perturb = axes[1]
    ax_perturb.scatter(perturb_df['x'], perturb_df['y'],
                      s=marker_size, alpha=alpha, c='red', edgecolors='darkred', linewidth=0.5)
    ax_perturb.set_xlim(x_lim)
    ax_perturb.set_ylim(y_lim)
    ax_perturb.set_xlabel('Temperature (°C)', fontsize=12, fontweight='bold')
    ax_perturb.set_ylabel('Humidity', fontsize=12, fontweight='bold')
    ax_perturb.set_title('Statistical Perturbation', fontsize=14, fontweight='bold', color='red')
    ax_perturb.grid(True, alpha=0.3, linestyle='--')
    ax_perturb.set_aspect('auto')
    
    # Add statistics text box for perturbed
    stats_text_perturb = (
        f'n = {len(perturb_df)}\n'
        f'μ(T) = {perturb_stats["mean_x"]:.2f}\n'
        f'μ(H) = {perturb_stats["mean_y"]:.3f}\n'
        f'σ(T) = {perturb_stats["std_x"]:.2f}\n'
        f'σ(H) = {perturb_stats["std_y"]:.3f}\n'
        f'r = {perturb_stats["correlation"]:.3f}'
    )
    ax_perturb.text(0.02, 0.98, stats_text_perturb,
                   transform=ax_perturb.transAxes,
                   fontsize=10, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.8),
                   family='monospace')
    
    # Overall title
    years = transition_name.replace('_to_', ' → ')
    fig.suptitle(f'Weather Transition: {years} | Frame {frame_num:03d}',
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    
    return fig


def visualize_transition(transition_dir: Path, output_subdir: str = "comparison_viz"):
    """
    Create enhanced visualizations for a transition.
    
    Args:
        transition_dir: Path to transition directory (e.g., Results/weather_transitions/2006_to_2007)
        output_subdir: Subdirectory name for output (default: "comparison_viz")
    """
    transition_dir = Path(transition_dir)
    transition_name = transition_dir.name
    
    print("=" * 70)
    print(f"Enhanced Visualization: {transition_name}")
    print("=" * 70)
    
    # Get CSV directory
    csv_dir = transition_dir / "perturbed" / "frames_csv"
    if not csv_dir.exists():
        print(f"Error: CSV directory not found: {csv_dir}")
        sys.exit(1)
    
    # Get all frame numbers
    interp_files = sorted(csv_dir.glob("frame_*_interp.csv"))
    frame_numbers = [int(f.stem.split('_')[1]) for f in interp_files]
    
    print(f"\nFound {len(frame_numbers)} frames")
    print(f"Frame range: {min(frame_numbers)} to {max(frame_numbers)}")
    
    # Calculate global bounds
    print("\nCalculating global bounds for consistent scaling...")
    x_min, x_max, y_min, y_max = get_global_bounds(transition_dir)
    print(f"  Temperature range: [{x_min:.2f}, {x_max:.2f}] °C")
    print(f"  Humidity range: [{y_min:.3f}, {y_max:.3f}]")
    
    # Create output directory
    output_dir = transition_dir / output_subdir
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nGenerating comparison visualizations...")
    print(f"Output directory: {output_dir}")
    
    # Generate frames
    for frame_num in tqdm(frame_numbers, desc="Rendering frames"):
        interp_file = csv_dir / f"frame_{frame_num:03d}_interp.csv"
        perturb_file = csv_dir / f"frame_{frame_num:03d}_perturb.csv"
        
        if not interp_file.exists() or not perturb_file.exists():
            print(f"\nWarning: Missing files for frame {frame_num}, skipping...")
            continue
        
        # Load data
        interp_df = pd.read_csv(interp_file)
        perturb_df = pd.read_csv(perturb_file)
        
        # Create visualization
        fig = create_comparison_frame(
            interp_df, perturb_df, frame_num,
            (x_min, x_max), (y_min, y_max),
            transition_name
        )
        
        # Save
        output_file = output_dir / f"frame_{frame_num:03d}_comparison.png"
        fig.savefig(output_file, dpi=150, bbox_inches='tight')
        plt.close(fig)
    
    print(f"\n✓ Saved {len(frame_numbers)} comparison frames to {output_dir}")
    
    # Create a summary statistics comparison plot
    print("\nCreating statistical comparison plots...")
    create_statistics_comparison_plots(csv_dir, frame_numbers, output_dir, transition_name)
    
    print("\n" + "=" * 70)
    print("Visualization Complete!")
    print("=" * 70)


def create_statistics_comparison_plots(csv_dir: Path, frame_numbers: list,
                                      output_dir: Path, transition_name: str):
    """
    Create plots comparing statistics between interpolated and perturbed frames.
    
    Args:
        csv_dir: Directory containing CSV frames
        frame_numbers: List of frame numbers
        output_dir: Output directory for plots
        transition_name: Name of transition
    """
    # Collect statistics for all frames
    interp_stats_list = []
    perturb_stats_list = []
    
    for frame_num in frame_numbers:
        interp_file = csv_dir / f"frame_{frame_num:03d}_interp.csv"
        perturb_file = csv_dir / f"frame_{frame_num:03d}_perturb.csv"
        
        interp_df = pd.read_csv(interp_file)
        perturb_df = pd.read_csv(perturb_file)
        
        interp_stats_list.append(calculate_statistics(interp_df))
        perturb_stats_list.append(calculate_statistics(perturb_df))
    
    # Create comparison plots for each statistic
    features = ['mean_x', 'mean_y', 'std_x', 'std_y', 'correlation']
    feature_labels = [
        'Mean Temperature (°C)',
        'Mean Humidity',
        'Std Dev Temperature (°C)',
        'Std Dev Humidity',
        'Correlation (T-H)'
    ]
    
    for feat, label in zip(features, feature_labels):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        interp_values = [s[feat] for s in interp_stats_list]
        perturb_values = [s[feat] for s in perturb_stats_list]
        
        ax.plot(frame_numbers, interp_values, 'b-', linewidth=2.5, 
               label='Pure Interpolation', marker='o', markersize=5, alpha=0.7)
        ax.plot(frame_numbers, perturb_values, 'r-', linewidth=2.5,
               label='Statistical Perturbation', marker='s', markersize=5, alpha=0.7)
        
        ax.set_xlabel('Frame', fontsize=13, fontweight='bold')
        ax.set_ylabel(label, fontsize=13, fontweight='bold')
        
        years = transition_name.replace('_to_', ' → ')
        ax.set_title(f'{label} Progression\nWeather: {years}', 
                    fontsize=14, fontweight='bold')
        ax.legend(fontsize=11, loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        
        feat_plot = output_dir / f'stats_{feat}_comparison.png'
        plt.savefig(feat_plot, dpi=150, bbox_inches='tight')
        plt.close()
    
    print(f"  ✓ Saved 5 statistical comparison plots")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Enhanced visualization for weather year transitions'
    )
    parser.add_argument('transition_dir', type=str,
                       help='Path to transition directory (e.g., Results/weather_transitions/2006_to_2007)')
    parser.add_argument('--output', type=str, default='comparison_viz',
                       help='Output subdirectory name (default: comparison_viz)')
    
    return parser.parse_args()


def main():
    """Main function."""
    args = parse_args()
    
    transition_dir = Path(args.transition_dir)
    
    if not transition_dir.exists():
        print(f"Error: Directory not found: {transition_dir}")
        print("\nUsage: python visualize_weather_transitions.py <transition_dir>")
        print("Example: python visualize_weather_transitions.py Results/weather_transitions/2006_to_2007")
        sys.exit(1)
    
    visualize_transition(transition_dir, args.output)


if __name__ == "__main__":
    main()
