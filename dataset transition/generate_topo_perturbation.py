"""
Unified pipeline for topological perturbation across dataset transitions.

Generates smooth topological transitions using incremental perturbation for:
- H0 Wasserstein
- H0 Bottleneck  
- H1 Wasserstein
- H1 Bottleneck

Usage:
    python generate_topo_perturbation.py <initial_dataset> <final_dataset> [options]

Examples:
    python generate_topo_perturbation.py dino bullseye
    python generate_topo_perturbation.py dino slant --n-frames 50
"""
import argparse
import sys
from pathlib import Path

from core.data_structures import ScatterPlot
from matching.matcher import HungarianMatcher
from matching.split_matcher import SplitMatcher
from matching.cluster_matcher import ClusterMatcher
from interpolation.interpolator import Interpolator
from interpolation.split_interpolator import SplitInterpolator
from interpolation.merge_interpolator import MergeInterpolator
from perturbation.topological import TopologicalPerturbation
from perturbation.recorder import PerturbationRecorder


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate topologically smooth transitions with incremental perturbation'
    )
    parser.add_argument('initial', type=str, help='Initial dataset name (e.g., dino)')
    parser.add_argument('final', type=str, help='Final dataset name (e.g., bullseye)')
    parser.add_argument('--n-frames', type=int, default=50, help='Number of frames (default: 50)')
    parser.add_argument('--merge-step', type=int, default=15, help='Merge step if initial > final (default: 15)')
    parser.add_argument('--split-step', type=int, default=40, help='Split step if initial < final (default: 40)')
    parser.add_argument('--max-strength', type=int, default=10, help='Max perturbation strength (default: 10)')
    parser.add_argument('--n-attempts', type=int, default=50, help='Attempts per strength (default: 50)')
    parser.add_argument('--threshold', type=float, default=0.01, help='Early stop threshold (default: 0.01)')
    parser.add_argument('--output-dir', type=str, default=None, help='Output directory')
    
    return parser.parse_args()


def create_interpolator(initial: ScatterPlot, final: ScatterPlot, args):
    """
    Create appropriate interpolator based on point counts.
    
    Returns:
        Tuple of (interpolator, scenario_name)
    """
    if initial.n_points == final.n_points:
        # Equal cardinality - use Hungarian
        print("   Scenario: EQUAL CARDINALITY")
        matcher = HungarianMatcher()
        mapping = matcher.match(initial, final)
        print(f"   Matched {len(mapping.one_to_one)} point pairs")
        
        interpolator = Interpolator(initial, final, mapping)
        scenario = "equal"
        
    elif initial.n_points < final.n_points:
        # Split scenario
        print(f"   Scenario: SPLIT ({initial.n_points} → {final.n_points})")
        
        matcher = SplitMatcher(random_state=42)
        mapping = matcher.match(initial, final)
        print(f"   Created {len(matcher.cluster_centroids)} clusters")
        
        interpolator = SplitInterpolator(
            initial=initial,
            final=final,
            matcher=matcher,
            split_step=args.split_step
        )
        scenario = f"split_at_{args.split_step}"
        print(f"   Split will occur at step {args.split_step}")
        
    else:  # initial.n_points > final.n_points
        # Merge scenario
        print(f"   Scenario: MERGE ({initial.n_points} → {final.n_points})")
        
        matcher = ClusterMatcher(random_state=42)
        mapping = matcher.match(initial, final)
        print(f"   Created {len(matcher.cluster_centroids)} clusters")
        
        interpolator = MergeInterpolator(
            initial=initial,
            final=final,
            matcher=matcher,
            merge_step=args.merge_step
        )
        scenario = f"merge_at_{args.merge_step}"
        print(f"   Merge will occur at step {args.merge_step}")
    
    return interpolator, scenario


def main():
    """Main pipeline."""
    args = parse_args()
    
    # Configuration
    initial_name = args.initial
    final_name = args.final
    n_frames = args.n_frames
    base_output_dir = args.output_dir or f"Results/{initial_name}_to_{final_name}/topological"
    
    print("=" * 70)
    print(f"Topological Perturbation Pipeline: {initial_name} → {final_name}")
    print("=" * 70)
    
    # Step 1: Load data
    print("\n1. Loading scatter plots...")
    try:
        initial = ScatterPlot.from_csv(f"data/{initial_name}.csv")
        final = ScatterPlot.from_csv(f"data/{final_name}.csv")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    
    print(f"   Initial: {initial}")
    print(f"   Final: {final}")
    
    # Step 2: Create interpolator
    print("\n2. Creating interpolator...")
    interpolator, scenario = create_interpolator(initial, final, args)
    
    # Step 3: Define topological metrics to process
    # Include both Wasserstein and Bottleneck (H0 and H1) variants
    topo_metrics = [
        ('wasserstein', 0, 'H0_wasserstein'),
        ('wasserstein', 1, 'H1_wasserstein'),
        ('bottleneck', 0, 'H0_bottleneck'),
        ('bottleneck', 1, 'H1_bottleneck')
    ]

    print("\n3. Processing topological perturbations...")
    print(f"   Metrics: H0/H1 × (Wasserstein + Bottleneck) = 4 variants")
    
    # Store results
    all_results = {}
    
    # Generate baseline interpolation once (reused as target for all metrics)
    print("\n   Generating baseline interpolation...")
    baseline_frames = list(interpolator.generate_frames(n_frames))
    print(f"   Generated {len(baseline_frames)} baseline frames")
    
    # Process each topological metric
    for metric_type, homology_dim, metric_name in topo_metrics:
        print(f"\n   Processing: {metric_name}")
        
        # Create perturbation instance
        perturber = TopologicalPerturbation(
            metric_type=metric_type,
            homology_dim=homology_dim,
            max_strength=args.max_strength,
            n_attempts_per_strength=args.n_attempts,
            early_stop_threshold=args.threshold,
            random_state=42
        )
        
        # Apply sequential perturbation
        _, perturbed_frames, metrics = perturber.process_sequential_perturbation(
            interpolator=interpolator,
            initial=initial,
            final=final,
            n_frames=n_frames
        )
        
        # Store results
        all_results[metric_name] = {
            'frames': perturbed_frames,
            'metrics': metrics
        }
    
    # Step 4: Save results
    print("\n4. Saving results...")
    
    # Save baseline interpolation
    baseline_dir = f"{base_output_dir}/baseline"
    Path(f"{baseline_dir}/frames").mkdir(parents=True, exist_ok=True)
    print(f"\n   Saving baseline interpolation to {baseline_dir}/")
    
    recorder = PerturbationRecorder(baseline_dir)
    recorder.save_frame_visualizations(baseline_frames, baseline_frames)  # Same for both
    recorder.save_frames_csv(baseline_frames, baseline_frames)
    
    # Save each topological perturbation variant
    for metric_name, result in all_results.items():
        metric_dir = f"{base_output_dir}/{metric_name}"
        print(f"\n   Saving {metric_name} to {metric_dir}/")
        
        recorder = PerturbationRecorder(metric_dir)
        
        # Save frames
        recorder.save_frame_visualizations(baseline_frames, result['frames'])
        recorder.save_frames_csv(baseline_frames, result['frames'])
        
        # Save metrics
        metrics_dict = {
            'pure_interpolated': result['metrics']['pure_interpolated_errors'],
            'perturbed': result['metrics']['perturbed_errors'],
            'ideal_target': result['metrics']['ideal_target_errors'],
            'strength_used': result['metrics']['strength_used']
        }
        
        # Note: Adapt save_metrics_csv for topological (simplified version)
        import csv
        import os
        metrics_file = os.path.join(metric_dir, 'metrics', 'topo_error.csv')
        os.makedirs(os.path.dirname(metrics_file), exist_ok=True)
        
        with open(metrics_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['frame', 'ideal_target_distance', 'pure_interpolation_distance', 
                           'perturbed_distance', 'strength_used', 
                           'pure_deviation_from_ideal', 'perturbed_deviation_from_ideal',
                           'abs_pure_deviation', 'abs_perturbed_deviation'])
            
            for i in range(len(metrics_dict['pure_interpolated'])):
                ideal_target = metrics_dict['ideal_target'][i]
                pure_dist = metrics_dict['pure_interpolated'][i]
                perturb_dist = metrics_dict['perturbed'][i]
                strength = metrics_dict['strength_used'][i]
                
                pure_deviation = pure_dist - ideal_target
                perturb_deviation = perturb_dist - ideal_target
                abs_pure_dev = abs(pure_deviation)
                abs_perturb_dev = abs(perturb_deviation)
                
                writer.writerow([i, ideal_target, pure_dist, perturb_dist, strength, 
                               pure_deviation, perturb_deviation, abs_pure_dev, abs_perturb_dev])
        
        print(f"      ✓ Saved metrics to {metrics_file}")
        
        # Plot distance progression
        import matplotlib.pyplot as plt
        plot_file = os.path.join(metric_dir, 'plots', 'distance_progression.png')
        os.makedirs(os.path.dirname(plot_file), exist_ok=True)
        
        frames = list(range(len(metrics_dict['pure_interpolated'])))
        
        plt.figure(figsize=(10, 6))
        plt.plot(frames, metrics_dict['ideal_target'], 'k--', linewidth=2, label='Ideal Target', alpha=0.7)
        plt.plot(frames, metrics_dict['pure_interpolated'], 'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        plt.plot(frames, metrics_dict['perturbed'], 'r-', linewidth=2, label='Perturbed', alpha=0.7)
        
        plt.xlabel('Frame', fontsize=12)
        plt.ylabel(f'Distance from Initial ({metric_name})', fontsize=12)
        plt.title(f'Distance Progression: {initial_name} → {final_name}\n{metric_name}', fontsize=14)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(plot_file, dpi=150)
        plt.close()
        
        print(f"      ✓ Saved plot to {plot_file}")
    
    # Step 5: Print summary
    print("\n" + "=" * 70)
    print("✓ Topological Perturbation Pipeline Complete!")
    print("=" * 70)
    print(f"\nOutput location: {base_output_dir}/")
    print(f"Scenario: {scenario}")
    print(f"\nGenerated:")
    print(f"  • Baseline: {base_output_dir}/baseline/")
    print(f"    - frames/ (PNG visualizations)")
    print(f"    - frames_csv/ (CSV point data)")
    print(f"")
    for metric_name in all_results.keys():
        print(f"  • {metric_name}: {base_output_dir}/{metric_name}/")
        print(f"    - frames/ (PNG visualizations)")
        print(f"    - frames_csv/ (CSV point data)")
        print(f"    - metrics/topo_error.csv")
    
    print(f"\nTotal frames per variant: {n_frames + 1}")
    print(f"Total variants: 1 baseline + 4 topological = 5 sets")


if __name__ == "__main__":
    main()
