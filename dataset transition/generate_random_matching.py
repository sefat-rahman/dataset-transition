"""
Generate random matching transition with topological distance calculation.
Performs random point matching and linear interpolation between dino and circle.
Calculates bottleneck and Wasserstein H0 and H1 distances for each frame.
"""
import csv
import random
from pathlib import Path
from typing import List, Tuple
import numpy as np

from core.data_structures import ScatterPlot
from matching.matcher import PointMapping, Matcher
from interpolation.interpolator import Interpolator, TransitionFrame
from constraints.calculators import TopologicalConstraint, TopologicalDistance


class RandomMatcher(Matcher):
    """
    Random point matching for scatter plot transitions.
    Creates random one-to-one correspondences between points.
    """
    
    def __init__(self, random_seed: int = None):
        """
        Initialize random matcher.
        
        Args:
            random_seed: Random seed for reproducibility (optional)
        """
        self.random_seed = random_seed
        if random_seed is not None:
            random.seed(random_seed)
            np.random.seed(random_seed)
    
    def match(self, initial: ScatterPlot, final: ScatterPlot) -> PointMapping:
        """
        Find random one-to-one matching between scatter plots.
        
        Args:
            initial: Initial scatter plot
            final: Final scatter plot
            
        Returns:
            PointMapping with random one-to-one correspondences
            
        Raises:
            ValueError: If point counts don't match
        """
        if initial.n_points != final.n_points:
            raise ValueError(
                f"Random matching requires equal point counts. "
                f"Got initial={initial.n_points}, final={final.n_points}"
            )
        
        # Get point IDs
        initial_ids = [p.id for p in initial.points]
        final_ids = [p.id for p in final.points]
        
        # Shuffle final IDs to create random matching
        shuffled_final_ids = final_ids.copy()
        random.shuffle(shuffled_final_ids)
        
        # Build mapping
        mapping = PointMapping()
        for initial_id, final_id in zip(initial_ids, shuffled_final_ids):
            mapping.add_one_to_one(initial_id, final_id)
        
        return mapping


def calculate_topological_distances(
    frame: TransitionFrame,
    target: TransitionFrame,
    topo_calc: TopologicalConstraint
) -> dict:
    """
    Calculate all topological distances between frame and target.
    
    Args:
        frame: Current frame
        target: Target frame (usually the final frame)
        topo_calc: Topological constraint calculator
        
    Returns:
        Dictionary with bottleneck and Wasserstein distances for H0 and H1
    """
    # Convert frames to ScatterPlots
    frame_plot = ScatterPlot(points=frame.points, name="frame")
    target_plot = ScatterPlot(points=target.points, name="target")
    
    # Compute persistence diagrams
    frame_result = topo_calc.calculate(frame_plot)
    target_result = topo_calc.calculate(target_plot)
    
    # Calculate distances for H0
    h0_bottleneck = TopologicalDistance.bottleneck_distance(
        frame_result['dgm_h0'],
        target_result['dgm_h0']
    )
    h0_wasserstein = TopologicalDistance.wasserstein_distance(
        frame_result['dgm_h0'],
        target_result['dgm_h0']
    )
    
    # Calculate distances for H1
    h1_bottleneck = TopologicalDistance.bottleneck_distance(
        frame_result['dgm_h1'],
        target_result['dgm_h1']
    )
    h1_wasserstein = TopologicalDistance.wasserstein_distance(
        frame_result['dgm_h1'],
        target_result['dgm_h1']
    )
    
    return {
        'h0_bottleneck': h0_bottleneck,
        'h0_wasserstein': h0_wasserstein,
        'h1_bottleneck': h1_bottleneck,
        'h1_wasserstein': h1_wasserstein
    }


def save_frame_to_csv(frame: TransitionFrame, output_path: Path):
    """
    Save a transition frame to CSV file.
    
    Args:
        frame: Frame to save
        output_path: Path to output CSV file
    """
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'x', 'y'])
        for point in frame.points:
            writer.writerow([point.id, point.x, point.y])


def main():
    """Main pipeline for random matching transition."""
    # Configuration
    initial_name = "dino"
    final_name = "circle"
    n_frames = 50
    random_seed = 42
    output_dir = Path("Results/random_matching_result")
    
    print("=" * 70)
    print(f"Random Matching Transition: {initial_name} → {final_name}")
    print("=" * 70)
    print(f"Random seed: {random_seed}")
    print(f"Number of frames: {n_frames}")
    print(f"Output directory: {output_dir}")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = output_dir / "frames"
    frames_dir.mkdir(exist_ok=True)
    
    # Load data
    print("\n1. Loading scatter plots...")
    initial = ScatterPlot.from_csv(f"data/{initial_name}.csv")
    final = ScatterPlot.from_csv(f"data/{final_name}.csv")
    print(f"   Initial ({initial_name}): {initial.n_points} points")
    print(f"   Final ({final_name}): {final.n_points} points")
    
    # Create random matching
    print("\n2. Creating random matching...")
    matcher = RandomMatcher(random_seed=random_seed)
    mapping = matcher.match(initial, final)
    print(f"   Created {len(mapping.one_to_one)} random point pairs")
    
    # Create interpolator
    print("\n3. Creating interpolator...")
    interpolator = Interpolator(initial, final, mapping)
    
    # Generate frames
    print("\n4. Generating interpolation frames...")
    frames = list(interpolator.generate_frames(n_frames))
    print(f"   Generated {len(frames)} frames")
    
    # Save frames
    print("\n5. Saving frames...")
    for i, frame in enumerate(frames):
        frame_path = frames_dir / f"frame_{i:03d}.csv"
        save_frame_to_csv(frame, frame_path)
    print(f"   Saved {len(frames)} frames to {frames_dir}")
    
    # Calculate topological distances
    print("\n6. Calculating topological distances...")
    topo_calc = TopologicalConstraint()
    
    # Use the initial frame as the reference for distance calculation
    initial_frame = frames[0]
    final_frame = frames[-1]
    
    # Calculate total distances between initial and final frames
    print("   Calculating total distances (initial to final)...")
    total_distances = calculate_topological_distances(final_frame, initial_frame, topo_calc)
    print(f"   Total H0 Bottleneck: {total_distances['h0_bottleneck']:.4f}")
    print(f"   Total H0 Wasserstein: {total_distances['h0_wasserstein']:.4f}")
    print(f"   Total H1 Bottleneck: {total_distances['h1_bottleneck']:.4f}")
    print(f"   Total H1 Wasserstein: {total_distances['h1_wasserstein']:.4f}")
    
    # Calculate distances for each frame from initial frame
    distances_data = []
    for i, frame in enumerate(frames):
        print(f"   Processing frame {i+1}/{len(frames)}...", end='\r')
        
        # Calculate actual distance from initial frame
        distances = calculate_topological_distances(frame, initial_frame, topo_calc)
        
        # Calculate ideal distances (linear progression)
        ideal_h0_bottleneck = frame.t * total_distances['h0_bottleneck']
        ideal_h0_wasserstein = frame.t * total_distances['h0_wasserstein']
        ideal_h1_bottleneck = frame.t * total_distances['h1_bottleneck']
        ideal_h1_wasserstein = frame.t * total_distances['h1_wasserstein']
        
        distances_data.append({
            'frame': i,
            't': frame.t,
            'h0_bottleneck': distances['h0_bottleneck'],
            'h0_wasserstein': distances['h0_wasserstein'],
            'h1_bottleneck': distances['h1_bottleneck'],
            'h1_wasserstein': distances['h1_wasserstein'],
            'ideal_h0_bottleneck': ideal_h0_bottleneck,
            'ideal_h0_wasserstein': ideal_h0_wasserstein,
            'ideal_h1_bottleneck': ideal_h1_bottleneck,
            'ideal_h1_wasserstein': ideal_h1_wasserstein
        })
    
    print(f"\n   Calculated distances for {len(frames)} frames")
    
    # Save distances to CSV
    print("\n7. Saving topological distances...")
    distances_csv = output_dir / "topological_distances.csv"
    with open(distances_csv, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'frame', 't', 
            'h0_bottleneck', 'ideal_h0_bottleneck',
            'h0_wasserstein', 'ideal_h0_wasserstein',
            'h1_bottleneck', 'ideal_h1_bottleneck',
            'h1_wasserstein', 'ideal_h1_wasserstein'
        ])
        writer.writeheader()
        writer.writerows(distances_data)
    
    print(f"   Saved distances to {distances_csv}")
    
    # Print summary statistics
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"\nOutput directory: {output_dir}")
    print(f"Frames saved: {len(frames)} files in {frames_dir}")
    print(f"Distances CSV: {distances_csv}")
    
    print("\nDistance ranges:")
    h0_bottleneck_values = [d['h0_bottleneck'] for d in distances_data]
    h0_wasserstein_values = [d['h0_wasserstein'] for d in distances_data]
    h1_bottleneck_values = [d['h1_bottleneck'] for d in distances_data]
    h1_wasserstein_values = [d['h1_wasserstein'] for d in distances_data]
    
    print(f"  H0 Bottleneck:  {min(h0_bottleneck_values):.4f} - {max(h0_bottleneck_values):.4f}")
    print(f"  H0 Wasserstein: {min(h0_wasserstein_values):.4f} - {max(h0_wasserstein_values):.4f}")
    print(f"  H1 Bottleneck:  {min(h1_bottleneck_values):.4f} - {max(h1_bottleneck_values):.4f}")
    print(f"  H1 Wasserstein: {min(h1_wasserstein_values):.4f} - {max(h1_wasserstein_values):.4f}")
    
    print("\n" + "=" * 70)
    print("DONE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
