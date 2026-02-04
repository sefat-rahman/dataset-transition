"""
Visualize interpolated vs perturbed frames with scatter plots and persistence diagrams.

Creates combined visualizations showing:
- Left: Overlaid scatter plots (blue=interpolated, red=perturbed)
- Right: Two rows of persistence diagrams (top=interpolated, bottom=perturbed)

Usage:
    python visualize_frames_with_pd.py <metric_dir> [--homology-dim 0/1] [--frame-numbers 0,5,10,15,20]

Examples:
    python visualize_frames_with_pd.py Results/dino_to_bullseye/topological/H0_wasserstein --homology-dim 0
    python visualize_frames_with_pd.py Results/dino_to_bullseye/topological/H1_wasserstein --homology-dim 1 --frame-numbers 0,10,20
"""

import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from ripser import ripser
from persim import plot_diagrams


def load_frame_from_csv(csv_path):
    """Load frame data from CSV file."""
    df = pd.read_csv(csv_path)
    coords = df[['x', 'y']].values
    return coords


def compute_persistence_diagram(coords, maxdim=1):
    """Compute persistence diagram for a scatter plot."""
    if len(coords) < 2:
        return None
    
    try:
        result = ripser(coords, maxdim=maxdim)
        diagrams = result['dgms']
        return diagrams
    except Exception as e:
        print(f"Warning: Persistence computation failed: {e}")
        return None


def create_combined_visualization(frame_num, interp_coords, pert_coords, 
                                  interp_dgms, pert_dgms, homology_dim,
                                  output_path):
    """
    Create combined visualization with scatter plots and persistence diagrams.
    
    Layout:
    +-------------------+-------------------+
    |                   |  Interp PD (H0)  |
    |  Scatter Plot     |  or (H1)         |
    |  (overlaid)       +-------------------+
    |                   |  Pert PD (H0)    |
    |                   |  or (H1)         |
    +-------------------+-------------------+
    """
    fig = plt.figure(figsize=(14, 6))
    
    # Create grid for subplots
    gs = fig.add_gridspec(2, 2, width_ratios=[1.2, 1], height_ratios=[1, 1],
                          hspace=0.3, wspace=0.3)
    
    # Left: Scatter plot (spans both rows)
    ax_scatter = fig.add_subplot(gs[:, 0])
    
    # Plot interpolated points (blue)
    ax_scatter.scatter(interp_coords[:, 0], interp_coords[:, 1], 
                      c='blue', alpha=0.6, s=30, label='Interpolated', edgecolors='darkblue', linewidths=0.5)
    
    # Plot perturbed points (red)
    ax_scatter.scatter(pert_coords[:, 0], pert_coords[:, 1], 
                      c='red', alpha=0.6, s=30, label='Perturbed', edgecolors='darkred', linewidths=0.5)
    
    ax_scatter.set_xlabel('X', fontsize=11)
    ax_scatter.set_ylabel('Y', fontsize=11)
    ax_scatter.set_title(f'Frame {frame_num}: Interpolated vs Perturbed', fontsize=13, fontweight='bold')
    ax_scatter.legend(loc='upper right', fontsize=10)
    ax_scatter.grid(True, alpha=0.3)
    ax_scatter.set_aspect('equal', adjustable='box')
    
    # Right top: Interpolated persistence diagram
    ax_pd_interp = fig.add_subplot(gs[0, 1])
    if interp_dgms is not None:
        dgm_to_plot = interp_dgms[homology_dim] if len(interp_dgms) > homology_dim else interp_dgms[0]
        # Remove infinite death times
        dgm_clean = dgm_to_plot[np.isfinite(dgm_to_plot).all(axis=1)]
        
        if len(dgm_clean) > 0:
            plot_diagrams(dgm_clean, ax=ax_pd_interp, legend=False)
            ax_pd_interp.set_title(f'Interpolated PD (H{homology_dim})', fontsize=11, fontweight='bold', color='blue')
        else:
            ax_pd_interp.text(0.5, 0.5, 'No features', ha='center', va='center', fontsize=10)
            ax_pd_interp.set_title(f'Interpolated PD (H{homology_dim})', fontsize=11, fontweight='bold', color='blue')
    else:
        ax_pd_interp.text(0.5, 0.5, 'Computation failed', ha='center', va='center', fontsize=10)
        ax_pd_interp.set_title(f'Interpolated PD (H{homology_dim})', fontsize=11, fontweight='bold', color='blue')
    
    # Right bottom: Perturbed persistence diagram
    ax_pd_pert = fig.add_subplot(gs[1, 1])
    if pert_dgms is not None:
        dgm_to_plot = pert_dgms[homology_dim] if len(pert_dgms) > homology_dim else pert_dgms[0]
        # Remove infinite death times
        dgm_clean = dgm_to_plot[np.isfinite(dgm_to_plot).all(axis=1)]
        
        if len(dgm_clean) > 0:
            plot_diagrams(dgm_clean, ax=ax_pd_pert, legend=False)
            ax_pd_pert.set_title(f'Perturbed PD (H{homology_dim})', fontsize=11, fontweight='bold', color='red')
        else:
            ax_pd_pert.text(0.5, 0.5, 'No features', ha='center', va='center', fontsize=10)
            ax_pd_pert.set_title(f'Perturbed PD (H{homology_dim})', fontsize=11, fontweight='bold', color='red')
    else:
        ax_pd_pert.text(0.5, 0.5, 'Computation failed', ha='center', va='center', fontsize=10)
        ax_pd_pert.set_title(f'Perturbed PD (H{homology_dim})', fontsize=11, fontweight='bold', color='red')
    
    plt.suptitle(f'Topological Comparison - Frame {frame_num}', fontsize=14, fontweight='bold', y=0.98)
    
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Visualize frames with persistence diagrams')
    parser.add_argument('metric_dir', type=str, 
                       help='Path to metric directory (e.g., Results/dino_to_bullseye/topological/H0_wasserstein)')
    parser.add_argument('--homology-dim', type=int, default=0, choices=[0, 1],
                       help='Homology dimension to visualize (default: 0)')
    parser.add_argument('--frame-numbers', type=str, default=None,
                       help='Comma-separated frame numbers to visualize (e.g., "0,5,10,15,20"). If not specified, all frames are processed.')
    parser.add_argument('--maxdim', type=int, default=1,
                       help='Maximum homology dimension to compute (default: 1)')
    
    args = parser.parse_args()
    
    metric_dir = Path(args.metric_dir)
    
    if not metric_dir.exists():
        print(f"Error: Directory not found: {metric_dir}")
        return
    
    # Determine frame numbers to process
    frames_csv_dir = metric_dir / 'frames_csv'
    if not frames_csv_dir.exists():
        print(f"Error: frames_csv directory not found: {frames_csv_dir}")
        return
    
    # Get all available frame numbers
    interp_files = sorted(frames_csv_dir.glob('frame_*_interp.csv'))
    available_frames = [int(f.stem.split('_')[1]) for f in interp_files]
    
    if args.frame_numbers:
        frame_numbers = [int(x.strip()) for x in args.frame_numbers.split(',')]
        # Validate frame numbers
        frame_numbers = [f for f in frame_numbers if f in available_frames]
        if not frame_numbers:
            print(f"Error: None of the specified frames exist. Available: {available_frames}")
            return
    else:
        frame_numbers = available_frames
    
    # Create output directory
    output_dir = metric_dir / 'combined_visualizations'
    output_dir.mkdir(exist_ok=True)
    
    print(f"\n{'='*70}")
    print(f"Visualizing Frames with Persistence Diagrams")
    print(f"{'='*70}")
    print(f"Metric directory: {metric_dir}")
    print(f"Homology dimension: H{args.homology_dim}")
    print(f"Frames to process: {len(frame_numbers)}")
    print(f"Output directory: {output_dir}")
    print(f"{'='*70}\n")
    
    # Process each frame
    for frame_num in frame_numbers:
        print(f"Processing frame {frame_num}...")
        
        # Load CSV data
        interp_csv = frames_csv_dir / f'frame_{frame_num:03d}_interp.csv'
        pert_csv = frames_csv_dir / f'frame_{frame_num:03d}_perturb.csv'
        
        if not interp_csv.exists() or not pert_csv.exists():
            print(f"  ⚠ Skipping frame {frame_num}: CSV files not found")
            continue
        
        interp_coords = load_frame_from_csv(interp_csv)
        pert_coords = load_frame_from_csv(pert_csv)
        
        # Compute persistence diagrams
        interp_dgms = compute_persistence_diagram(interp_coords, maxdim=args.maxdim)
        pert_dgms = compute_persistence_diagram(pert_coords, maxdim=args.maxdim)
        
        # Create visualization
        output_path = output_dir / f'frame_{frame_num:02d}_comparison.png'
        create_combined_visualization(
            frame_num, interp_coords, pert_coords,
            interp_dgms, pert_dgms, args.homology_dim,
            output_path
        )
    
    print(f"\n{'='*70}")
    print(f"✓ Complete! Generated {len(frame_numbers)} visualizations")
    print(f"  Output: {output_dir}/")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
