"""
Combined metrics visualization for all weather year transitions.

Aggregates metrics from all year-to-year transitions and creates unified plots
showing the progression across multiple years (e.g., 2006 → 2016).

Usage:
    python visualize_combined_metrics.py
    python visualize_combined_metrics.py --base-dir Results/weather_transitions
    python visualize_combined_metrics.py --output combined_analysis
"""

import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple


def extract_years_from_transition_name(transition_name: str) -> Tuple[int, int]:
    """
    Extract start and end years from transition directory name.
    
    Args:
        transition_name: Directory name like "2006_to_2007"
    
    Returns:
        Tuple of (start_year, end_year)
    """
    parts = transition_name.split('_to_')
    if len(parts) != 2:
        raise ValueError(f"Invalid transition name format: {transition_name}")
    return int(parts[0]), int(parts[1])


def load_transition_metrics(transition_dir: Path) -> pd.DataFrame:
    """
    Load feature_values.csv from a transition directory.
    
    Args:
        transition_dir: Path to transition directory
    
    Returns:
        DataFrame with metrics, or None if file not found
    """
    csv_dir = transition_dir / "perturbed" / "frames_csv"
    
    if not csv_dir.exists():
        print(f"Warning: CSV directory not found in {transition_dir.name}")
        return None
    
    # We'll read from CSV files directly
    interp_files = sorted(csv_dir.glob("frame_*_interp.csv"))
    perturb_files = sorted(csv_dir.glob("frame_*_perturb.csv"))
    
    if not interp_files or not perturb_files:
        print(f"Warning: No CSV files found in {transition_dir.name}")
        return None
    
    metrics_data = []
    
    for interp_file, perturb_file in zip(interp_files, perturb_files):
        frame_num = int(interp_file.stem.split('_')[1])
        
        # Load and calculate stats for interpolated
        interp_df = pd.read_csv(interp_file)
        interp_stats = calculate_statistics(interp_df)
        interp_stats['frame'] = frame_num
        interp_stats['type'] = 'interpolation'
        metrics_data.append(interp_stats)
        
        # Load and calculate stats for perturbed
        perturb_df = pd.read_csv(perturb_file)
        perturb_stats = calculate_statistics(perturb_df)
        perturb_stats['frame'] = frame_num
        perturb_stats['type'] = 'perturbation'
        metrics_data.append(perturb_stats)
    
    return pd.DataFrame(metrics_data)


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


def aggregate_all_transitions(base_dir: Path) -> Dict[str, pd.DataFrame]:
    """
    Load and aggregate metrics from all transitions.
    
    Args:
        base_dir: Base directory containing transition folders
    
    Returns:
        Dictionary with 'interpolation' and 'perturbation' DataFrames
    """
    # Find all transition directories
    transition_dirs = sorted([d for d in base_dir.iterdir() 
                             if d.is_dir() and '_to_' in d.name])
    
    if not transition_dirs:
        print(f"No transition directories found in {base_dir}")
        sys.exit(1)
    
    print(f"\nFound {len(transition_dirs)} transitions:")
    for td in transition_dirs:
        print(f"  - {td.name}")
    
    # Sort by start year
    transition_dirs.sort(key=lambda d: extract_years_from_transition_name(d.name)[0])
    
    all_interp_data = []
    all_perturb_data = []
    cumulative_frame_offset = 0
    
    for transition_dir in transition_dirs:
        print(f"\nLoading {transition_dir.name}...")
        
        start_year, end_year = extract_years_from_transition_name(transition_dir.name)
        metrics_df = load_transition_metrics(transition_dir)
        
        if metrics_df is None:
            continue
        
        # Split by type
        interp_df = metrics_df[metrics_df['type'] == 'interpolation'].copy()
        perturb_df = metrics_df[metrics_df['type'] == 'perturbation'].copy()
        
        # Add year information
        interp_df['start_year'] = start_year
        interp_df['end_year'] = end_year
        interp_df['transition'] = f"{start_year}→{end_year}"
        
        perturb_df['start_year'] = start_year
        perturb_df['end_year'] = end_year
        perturb_df['transition'] = f"{start_year}→{end_year}"
        
        # Adjust frame numbers to be cumulative across transitions
        # Skip first frame of subsequent transitions to avoid duplication
        if cumulative_frame_offset > 0:
            interp_df = interp_df[interp_df['frame'] > 0]
            perturb_df = perturb_df[perturb_df['frame'] > 0]
        
        interp_df['global_frame'] = interp_df['frame'] + cumulative_frame_offset
        perturb_df['global_frame'] = perturb_df['frame'] + cumulative_frame_offset
        
        all_interp_data.append(interp_df)
        all_perturb_data.append(perturb_df)
        
        # Update offset for next transition
        cumulative_frame_offset += len(interp_df['frame'].unique())
        
        print(f"  Loaded {len(interp_df)} frames")
    
    # Combine all transitions
    combined_interp = pd.concat(all_interp_data, ignore_index=True)
    combined_perturb = pd.concat(all_perturb_data, ignore_index=True)
    
    print(f"\n✓ Combined total frames:")
    print(f"  - Interpolation: {len(combined_interp)}")
    print(f"  - Perturbation: {len(combined_perturb)}")
    
    return {
        'interpolation': combined_interp,
        'perturbation': combined_perturb
    }


def create_combined_plots(data: Dict[str, pd.DataFrame], output_dir: Path, 
                         base_dir: Path):
    """
    Create combined plots showing all transitions together.
    
    Args:
        data: Dictionary with 'interpolation' and 'perturbation' DataFrames
        output_dir: Output directory for plots
        base_dir: Base directory (for title)
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    interp_df = data['interpolation']
    perturb_df = data['perturbation']
    
    # Get transition boundaries for vertical lines
    transitions = interp_df.groupby('transition')['global_frame'].min().sort_values()
    
    # Features to plot
    features = ['mean_x', 'mean_y', 'std_x', 'std_y', 'correlation']
    feature_labels = [
        'Mean Temperature (°C)',
        'Mean Humidity',
        'Std Dev Temperature (°C)',
        'Std Dev Humidity',
        'Correlation (T-H)'
    ]
    feature_files = [
        'mean_temperature',
        'mean_humidity',
        'std_temperature',
        'std_humidity',
        'correlation'
    ]
    
    print("\nCreating combined plots...")
    
    # Create individual feature plots
    for feat, label, filename in zip(features, feature_labels, feature_files):
        print(f"  Creating {label} plot...")
        
        fig, ax = plt.subplots(figsize=(16, 6))
        
        # Plot lines
        ax.plot(interp_df['global_frame'], interp_df[feat], 
               'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        ax.plot(perturb_df['global_frame'], perturb_df[feat],
               'r-', linewidth=2, label='Statistical Perturbation', alpha=0.7)
        
        # Add vertical lines at transition boundaries
        for transition_name, frame_start in transitions.items():
            if frame_start > 0:  # Skip the first transition
                ax.axvline(x=frame_start, color='gray', linestyle='--', 
                          linewidth=1, alpha=0.5)
        
        # Add transition labels at the top
        for transition_name, frame_start in transitions.items():
            # Find the middle of this transition
            next_transitions = transitions[transitions > frame_start]
            if len(next_transitions) > 0:
                frame_end = next_transitions.iloc[0]
            else:
                frame_end = interp_df['global_frame'].max()
            
            frame_mid = (frame_start + frame_end) / 2
            ax.text(frame_mid, ax.get_ylim()[1], transition_name,
                   ha='center', va='bottom', fontsize=9, 
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='wheat', alpha=0.3))
        
        ax.set_xlabel('Frame (Across All Transitions)', fontsize=13, fontweight='bold')
        ax.set_ylabel(label, fontsize=13, fontweight='bold')
        ax.set_title(f'{label} Progression Across All Years\nWeather Data: 2006 → 2016', 
                    fontsize=14, fontweight='bold')
        ax.legend(fontsize=11, loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        
        output_file = output_dir / f'combined_{filename}.png'
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"    ✓ Saved to {output_file}")
    
    # Create a comprehensive overview plot with all features
    print("  Creating comprehensive overview plot...")
    
    fig, axes = plt.subplots(5, 1, figsize=(16, 18))
    fig.suptitle('Complete Statistical Progression: Weather 2006 → 2016', 
                fontsize=16, fontweight='bold', y=0.995)
    
    for idx, (feat, label) in enumerate(zip(features, feature_labels)):
        ax = axes[idx]
        
        # Plot lines
        ax.plot(interp_df['global_frame'], interp_df[feat], 
               'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        ax.plot(perturb_df['global_frame'], perturb_df[feat],
               'r-', linewidth=2, label='Statistical Perturbation', alpha=0.7)
        
        # Add vertical lines at transition boundaries
        for transition_name, frame_start in transitions.items():
            if frame_start > 0:
                ax.axvline(x=frame_start, color='gray', linestyle='--', 
                          linewidth=1, alpha=0.5)
        
        # Add transition labels (only on top plot)
        if idx == 0:
            for transition_name, frame_start in transitions.items():
                next_transitions = transitions[transitions > frame_start]
                if len(next_transitions) > 0:
                    frame_end = next_transitions.iloc[0]
                else:
                    frame_end = interp_df['global_frame'].max()
                
                frame_mid = (frame_start + frame_end) / 2
                ax.text(frame_mid, ax.get_ylim()[1], transition_name,
                       ha='center', va='bottom', fontsize=8,
                       bbox=dict(boxstyle='round,pad=0.2', facecolor='wheat', alpha=0.3))
        
        ax.set_ylabel(label, fontsize=11, fontweight='bold')
        ax.legend(fontsize=9, loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # Only show x-label on bottom plot
        if idx == len(features) - 1:
            ax.set_xlabel('Frame (Across All Transitions)', fontsize=12, fontweight='bold')
    
    plt.tight_layout(rect=[0, 0, 1, 0.99])
    
    output_file = output_dir / 'combined_all_features_overview.png'
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"    ✓ Saved to {output_file}")
    
    # Create a summary statistics table
    print("  Creating summary statistics table...")
    
    summary_data = []
    for transition_name in interp_df['transition'].unique():
        trans_interp = interp_df[interp_df['transition'] == transition_name]
        trans_perturb = perturb_df[perturb_df['transition'] == transition_name]
        
        for feat in features:
            interp_mean = trans_interp[feat].mean()
            perturb_mean = trans_perturb[feat].mean()
            interp_std = trans_interp[feat].std()
            perturb_std = trans_perturb[feat].std()
            
            summary_data.append({
                'transition': transition_name,
                'feature': feat,
                'interp_mean': interp_mean,
                'perturb_mean': perturb_mean,
                'interp_std': interp_std,
                'perturb_std': perturb_std
            })
    
    summary_df = pd.DataFrame(summary_data)
    summary_file = output_dir / 'combined_summary_statistics.csv'
    summary_df.to_csv(summary_file, index=False)
    print(f"    ✓ Saved to {summary_file}")
    
    print(f"\n✓ All combined plots saved to {output_dir}")


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Create combined metrics visualization across all weather year transitions'
    )
    parser.add_argument('--base-dir', type=str, 
                       default='Results/weather_transitions',
                       help='Base directory containing transition folders')
    parser.add_argument('--output', type=str, default='combined_metrics',
                       help='Output subdirectory name (default: combined_metrics)')
    
    return parser.parse_args()


def main():
    """Main function."""
    args = parse_args()
    
    base_dir = Path(args.base_dir)
    
    if not base_dir.exists():
        print(f"Error: Base directory not found: {base_dir}")
        sys.exit(1)
    
    print("=" * 70)
    print("Combined Metrics Visualization: All Weather Transitions")
    print("=" * 70)
    print(f"Base directory: {base_dir}")
    
    # Load and aggregate all transition data
    combined_data = aggregate_all_transitions(base_dir)
    
    # Create output directory
    output_dir = base_dir / args.output
    
    # Create combined plots
    create_combined_plots(combined_data, output_dir, base_dir)
    
    print("\n" + "=" * 70)
    print("Combined Visualization Complete!")
    print("=" * 70)
    print(f"\nOutput location: {output_dir}")
    print("\nGenerated files:")
    print("  - combined_mean_temperature.png")
    print("  - combined_mean_humidity.png")
    print("  - combined_std_temperature.png")
    print("  - combined_std_humidity.png")
    print("  - combined_correlation.png")
    print("  - combined_all_features_overview.png (comprehensive view)")
    print("  - combined_summary_statistics.csv")


if __name__ == "__main__":
    main()
