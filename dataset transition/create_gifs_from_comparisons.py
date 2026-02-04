"""
Create animated GIFs from comparison visualization folders.
Generates GIFs for random_only, perturb_only, and combined visualizations.
"""
from pathlib import Path
from PIL import Image
import numpy as np


def create_gif_from_frames(frames_dir, output_path, fps=10, duration=None, resize_factor=0.5):
    """
    Create an animated GIF from a directory of PNG frames.
    
    Args:
        frames_dir: Directory containing frame images
        output_path: Path to save the output GIF
        fps: Frames per second (default: 10)
        duration: Duration per frame in milliseconds (overrides fps if provided)
        resize_factor: Factor to resize images (0.5 = 50% of original size)
    """
    frames_dir = Path(frames_dir)
    
    # Get all frame files sorted by name
    frame_files = sorted(frames_dir.glob("frame_*.png"))
    
    if len(frame_files) == 0:
        print(f"  Warning: No frames found in {frames_dir}")
        return False
    
    print(f"  Loading {len(frame_files)} frames from {frames_dir.name}...")
    
    # Load and resize all frames
    images = []
    for i, frame_file in enumerate(frame_files):
        img = Image.open(frame_file)
        
        # Resize to reduce file size and memory usage
        if resize_factor != 1.0:
            new_size = (int(img.width * resize_factor), int(img.height * resize_factor))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Convert to RGB if needed (GIF doesn't support RGBA well)
        if img.mode == 'RGBA':
            img = img.convert('RGB')
        
        images.append(img)
        
        if (i + 1) % 10 == 0:
            print(f"    Loaded {i + 1}/{len(frame_files)} frames...", end='\r')
    
    print(f"    Loaded {len(frame_files)} frames      ")
    
    # Calculate duration per frame
    if duration is None:
        duration = int(1000 / fps)  # Convert fps to milliseconds per frame
    
    # Save as GIF
    print(f"  Creating GIF with {len(images)} frames at {fps} fps...")
    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=0,
        optimize=True  # Enable optimization to reduce file size
    )
    
    print(f"  Saved GIF to {output_path}")
    return True


def process_metric_gifs(metric_name, comparison_dir, output_dir, fps=10):
    """
    Create GIFs for all visualization types of a specific metric.
    
    Args:
        metric_name: Name of the metric
        comparison_dir: Directory containing comparison visualizations
        output_dir: Directory to save output GIFs
        fps: Frames per second
    """
    comparison_dir = Path(comparison_dir)
    output_dir = Path(output_dir)
    
    print(f"\nProcessing {metric_name}...")
    
    # Check if comparison directory exists
    if not comparison_dir.exists():
        print(f"  Error: Directory not found: {comparison_dir}")
        return
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Define subdirectories and their output GIF names
    viz_types = [
        ('random_only', f'{metric_name}_random_only.gif'),
        ('perturb_only', f'{metric_name}_perturb_only.gif'),
        ('combined', f'{metric_name}_combined.gif')
    ]
    
    success_count = 0
    for subdir_name, gif_name in viz_types:
        frames_dir = comparison_dir / subdir_name
        output_path = output_dir / gif_name
        
        if frames_dir.exists():
            if create_gif_from_frames(frames_dir, output_path, fps=fps):
                success_count += 1
        else:
            print(f"  Warning: Subdirectory not found: {frames_dir}")
    
    print(f"  Successfully created {success_count} GIFs for {metric_name}")


def main():
    """Main pipeline for GIF creation."""
    # Configuration
    base_dir = Path("Results/random_matching_result")
    gifs_output_dir = base_dir / "gifs"
    fps = 10  # Frames per second for the GIFs
    
    # Define metrics and their comparison directories
    metrics = [
        ('H0_Bottleneck', base_dir / "comparison_H0_bottleneck"),
        ('H1_Bottleneck', base_dir / "comparison_H1_bottleneck"),
        ('H0_Wasserstein', base_dir / "comparison_H0_wasserstein"),
        ('H1_Wasserstein', base_dir / "comparison_H1_wasserstein")
    ]
    
    print("=" * 70)
    print("Creating GIFs from Comparison Visualizations")
    print("=" * 70)
    print(f"FPS: {fps}")
    print(f"Output directory: {gifs_output_dir}")
    
    # Create GIFs for each metric
    for metric_name, comparison_dir in metrics:
        process_metric_gifs(metric_name, comparison_dir, gifs_output_dir, fps=fps)
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)
    print(f"\nAll GIFs saved to: {gifs_output_dir}")
    print("\nGenerated GIFs:")
    
    # List all generated GIFs
    if gifs_output_dir.exists():
        gif_files = sorted(gifs_output_dir.glob("*.gif"))
        for gif_file in gif_files:
            file_size = gif_file.stat().st_size / (1024 * 1024)  # Convert to MB
            print(f"  - {gif_file.name} ({file_size:.2f} MB)")
    
    print("\nGIF Types:")
    print("  - *_random_only.gif: Random matching frames (blue)")
    print("  - *_perturb_only.gif: Perturbation frames (red)")
    print("  - *_combined.gif: Overlay of both (blue + red)")


if __name__ == "__main__":
    main()
