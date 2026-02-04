"""
Visualize all frames from random matching transition.
Creates both an animated GIF and a grid of selected frames.
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from pathlib import Path
import numpy as np


def load_frame(frame_path):
    """Load a frame from CSV file."""
    df = pd.read_csv(frame_path)
    return df['x'].values, df['y'].values


def create_frame_grid(frames_dir, output_path, n_rows=5, n_cols=5):
    """
    Create a grid of selected frames.
    
    Args:
        frames_dir: Directory containing frame CSV files
        output_path: Path to save the output image
        n_rows: Number of rows in the grid
        n_cols: Number of columns in the grid
    """
    # Get all frame files
    frame_files = sorted(frames_dir.glob("frame_*.csv"))
    total_frames = len(frame_files)
    
    # Select frames evenly distributed across the transition
    n_frames_to_plot = n_rows * n_cols
    indices = np.linspace(0, total_frames - 1, n_frames_to_plot, dtype=int)
    
    # Create figure
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(20, 20))
    fig.suptitle('Random Matching Transition: Dino → Circle', fontsize=20, y=0.995)
    
    # Plot each selected frame
    for idx, (ax, frame_idx) in enumerate(zip(axes.flatten(), indices)):
        x, y = load_frame(frame_files[frame_idx])
        
        ax.scatter(x, y, alpha=0.6, s=20, c='steelblue')
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.set_aspect('equal')
        ax.set_title(f'Frame {frame_idx} (t={frame_idx/(total_frames-1):.2f})', fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Grid visualization saved to {output_path}")
    plt.close()


def create_animation(frames_dir, output_path, fps=10):
    """
    Create an animated GIF showing all frames.
    
    Args:
        frames_dir: Directory containing frame CSV files
        output_path: Path to save the GIF
        fps: Frames per second
    """
    # Get all frame files
    frame_files = sorted(frames_dir.glob("frame_*.csv"))
    total_frames = len(frame_files)
    
    print(f"Creating animation with {total_frames} frames...")
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Initialize with first frame
    x, y = load_frame(frame_files[0])
    scatter = ax.scatter(x, y, alpha=0.6, s=30, c='steelblue')
    title = ax.set_title('Frame 0 (t=0.00)', fontsize=14)
    
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.set_xlabel('X', fontsize=12)
    ax.set_ylabel('Y', fontsize=12)
    
    def update(frame_idx):
        """Update function for animation."""
        x, y = load_frame(frame_files[frame_idx])
        scatter.set_offsets(np.c_[x, y])
        t = frame_idx / (total_frames - 1)
        title.set_text(f'Frame {frame_idx} (t={t:.2f})')
        return scatter, title
    
    # Create animation
    anim = FuncAnimation(fig, update, frames=total_frames, interval=1000/fps, blit=True)
    
    # Save as GIF
    writer = PillowWriter(fps=fps)
    anim.save(output_path, writer=writer)
    print(f"Animation saved to {output_path}")
    plt.close()


def plot_all_frames_overlaid(frames_dir, output_path):
    """
    Plot all frames overlaid with color gradient.
    
    Args:
        frames_dir: Directory containing frame CSV files
        output_path: Path to save the output image
    """
    # Get all frame files
    frame_files = sorted(frames_dir.glob("frame_*.csv"))
    total_frames = len(frame_files)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 12))
    
    # Create colormap
    colors = plt.cm.viridis(np.linspace(0, 1, total_frames))
    
    # Plot all frames
    for idx, frame_file in enumerate(frame_files):
        x, y = load_frame(frame_file)
        alpha = 0.3 + 0.4 * (idx / (total_frames - 1))  # Increase alpha over time
        ax.scatter(x, y, alpha=alpha, s=10, c=[colors[idx]], label=f'Frame {idx}' if idx % 10 == 0 else '')
    
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect('equal')
    ax.set_title('All Frames Overlaid: Dino → Circle', fontsize=16)
    ax.set_xlabel('X', fontsize=12)
    ax.set_ylabel('Y', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Add colorbar
    sm = plt.cm.ScalarMappable(cmap=plt.cm.viridis, norm=plt.Normalize(vmin=0, vmax=1))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax)
    cbar.set_label('Transition Progress (t)', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Overlaid visualization saved to {output_path}")
    plt.close()


def main():
    """Main visualization pipeline."""
    # Configuration
    frames_dir = Path("Results/random_matching_result/frames")
    output_dir = Path("Results/random_matching_result/visualizations")
    
    print("=" * 70)
    print("Random Matching Visualization")
    print("=" * 70)
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Check frames directory
    frame_files = sorted(frames_dir.glob("frame_*.csv"))
    print(f"\nFound {len(frame_files)} frames in {frames_dir}")
    
    if len(frame_files) == 0:
        print("Error: No frame files found!")
        return
    
    # Create visualizations
    print("\n1. Creating frame grid...")
    create_frame_grid(
        frames_dir,
        output_dir / "frame_grid.png",
        n_rows=5,
        n_cols=5
    )
    
    print("\n2. Creating overlaid plot...")
    plot_all_frames_overlaid(
        frames_dir,
        output_dir / "frames_overlaid.png"
    )
    
    print("\n3. Creating animation...")
    create_animation(
        frames_dir,
        output_dir / "animation.gif",
        fps=10
    )
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)
    print(f"\nAll visualizations saved to: {output_dir}")
    print(f"  - frame_grid.png: 5x5 grid of selected frames")
    print(f"  - frames_overlaid.png: All frames overlaid with color gradient")
    print(f"  - animation.gif: Animated transition")


if __name__ == "__main__":
    main()
