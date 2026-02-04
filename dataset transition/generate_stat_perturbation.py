"""
Unified pipeline for statistical perturbation across any dataset pair.

Usage:
    python generate_stat_perturbation.py <initial_dataset> <final_dataset> [options]

Examples:
    python generate_stat_perturbation.py dino bullseye
    python generate_stat_perturbation.py dino slant --split-step 40
    python generate_stat_perturbation.py slant dino --merge-step 15
"""
import argparse
import sys
from pathlib import Path

from core.data_structures import ScatterPlot
from constraints.calculators import StatisticalConstraint
from matching.matcher import HungarianMatcher
from matching.split_matcher import SplitMatcher
from matching.cluster_matcher import ClusterMatcher
from interpolation.interpolator import Interpolator
from interpolation.split_interpolator import SplitInterpolator
from interpolation.merge_interpolator import MergeInterpolator
from perturbation.statistical import StatisticalPerturbation
from perturbation.recorder import PerturbationRecorder


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate scatter plot transition with statistical perturbation'
    )
    parser.add_argument('initial', type=str, help='Initial dataset name (e.g., dino)')
    parser.add_argument('final', type=str, help='Final dataset name (e.g., bullseye)')
    parser.add_argument('--n-frames', type=int, default=50, help='Number of frames (default: 50)')
    parser.add_argument('--merge-step', type=int, default=15, help='Merge step if initial > final (default: 15)')
    parser.add_argument('--split-step', type=int, default=40, help='Split step if initial < final (default: 40)')
    parser.add_argument('--max-strength', type=int, default=10, help='Max perturbation strength (default: 10)')
    parser.add_argument('--n-attempts', type=int, default=50, help='Attempts per strength (default: 50)')
    parser.add_argument('--threshold', type=float, default=0.01, help='Early stop threshold (default: 0.01)')
    parser.add_argument('--output-dir', type=str, default=None, help='Output directory (default: Results/{initial}_to_{final}/stat)')
    
    return parser.parse_args()


def main():
    """Main pipeline."""
    args = parse_args()
    
    # Configuration
    initial_name = args.initial
    final_name = args.final
    n_frames = args.n_frames
    output_dir = args.output_dir or f"Results/{initial_name}_to_{final_name}/stat"
    
    print("=" * 70)
    print(f"Statistical Perturbation Pipeline: {initial_name} → {final_name}")
    print("=" * 70)
    
    # Step 1: Load data
    print("\n1. Loading scatter plots...")
    try:
        initial = ScatterPlot.from_csv(f"data/{initial_name}.csv")
        final = ScatterPlot.from_csv(f"data/{final_name}.csv")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print(f"Available datasets in data/: {list(Path('data').glob('*.csv'))}")
        sys.exit(1)
    
    print(f"   Initial: {initial}")
    print(f"   Final: {final}")
    
    # Step 2: Determine scenario and create matcher + interpolator
    print("\n2. Determining scenario and creating matcher...")
    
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
        print(f"   Points to split: {final.n_points - initial.n_points}")
        
        matcher = SplitMatcher(random_state=42)
        mapping = matcher.match(initial, final)
        print(f"   Created {len(matcher.cluster_centroids)} clusters (on final points)")
        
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
        print(f"   Points to merge: {initial.n_points - final.n_points}")
        
        matcher = ClusterMatcher(random_state=42)
        mapping = matcher.match(initial, final)
        print(f"   Created {len(matcher.cluster_centroids)} clusters (on initial points)")
        
        interpolator = MergeInterpolator(
            initial=initial,
            final=final,
            matcher=matcher,
            merge_step=args.merge_step
        )
        scenario = f"merge_at_{args.merge_step}"
        print(f"   Merge will occur at step {args.merge_step}")
    
    # Step 3: Apply statistical perturbation
    print("\n3. Applying statistical perturbation...")
    perturber = StatisticalPerturbation(
        max_strength=args.max_strength,
        n_attempts_per_strength=args.n_attempts,
        early_stop_threshold=args.threshold,
        random_state=42
    )
    
    interpolated_frames, perturbed_frames, metrics_history = perturber.process_frames_with_interpolator(
        interpolator=interpolator,
        initial=initial,
        final=final,
        n_frames=n_frames
    )
    
    # Step 4: Record results
    print("\n4. Recording results...")
    recorder = PerturbationRecorder(output_dir)
    
    # Compute initial and final statistics
    stat_calc = StatisticalConstraint()
    initial_stats = stat_calc.calculate(initial)
    final_stats = stat_calc.calculate(final)
    
    # Save metrics
    recorder.save_metrics_csv(metrics_history, n_frames)
    
    # Generate comparison plots
    recorder.plot_metric_comparisons(metrics_history)
    
    # Save frame visualizations
    recorder.save_frame_visualizations(interpolated_frames, perturbed_frames)
    
    # Save frames as CSV for later reuse
    recorder.save_frames_csv(interpolated_frames, perturbed_frames)
    
    # Save detailed error breakdown
    recorder.save_detailed_error_breakdown(
        metrics_history, 
        initial_stats, 
        final_stats
    )
    
    # Generate summary
    recorder.generate_summary(metrics_history, f"{initial_name}_to_{final_name}")
    
    print("\n" + "=" * 70)
    print("✓ Statistical Perturbation Pipeline Complete!")
    print("=" * 70)
    print(f"\nOutput location: {output_dir}/")
    print(f"Scenario: {scenario}")
    print(f"\nGenerated:")
    print(f"  • Metrics: {output_dir}/metrics/")
    print(f"    - stat_error.csv (overall errors + improvement)")
    print(f"    - error_breakdown.csv (individual component errors)")
    print(f"  • Plots: {output_dir}/plots/")
    print(f"  • Frames: {output_dir}/frames/ (PNG visualizations)")
    print(f"  • Frame Data: {output_dir}/frames_csv/ (CSV point data)")
    print(f"  • Summary: {output_dir}/summary.txt")


if __name__ == "__main__":
    main()
