"""
Dataset Transition Pipeline with Perturbation
==============================================

Generates smooth transitions between scatter plot datasets while preserving
statistical, topological, or density constraints through adaptive perturbation.

Pipeline:
1. Load source and target datasets
2. Match points (one-to-one, merge, or split based on cardinality)
3. Generate interpolation frames
4. Apply perturbation to achieve smooth constraint preservation
5. Save results (frames, metrics, visualizations)

Usage:
    python run.py <source> <target> --constraint <stat|topo|density> [options]

Examples:
    # Statistical perturbation (default)
    python run.py dino bullseye --constraint stat --frames 50
    
    # Topological perturbation with H0 Wasserstein
    python run.py dino slant --constraint topo --metric H0_wasserstein
    
    # Density perturbation
    python run.py slant dino --constraint density --frames 50

Options:
    --constraint: Type of constraint (stat, topo, density)
    --frames: Number of intermediate frames (default: 50)
    --strength: Max perturbation strength (default: 10)
    --attempts: Attempts per strength level (default: 50)
    --output: Output directory (default: Results/<source>_to_<target>)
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
from perturbation.statistical import StatisticalPerturbation
from perturbation.recorder import PerturbationRecorder
from constraints.calculators import StatisticalConstraint


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate smooth dataset transitions with constraint preservation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Required arguments
    parser.add_argument('source', type=str, help='Source dataset name (e.g., dino)')
    parser.add_argument('target', type=str, help='Target dataset name (e.g., bullseye)')
    
    # Constraint type
    parser.add_argument('--constraint', type=str, default='stat',
                       choices=['stat', 'topo', 'density'],
                       help='Constraint type to preserve (default: stat)')
    
    # Perturbation parameters
    parser.add_argument('--frames', type=int, default=50,
                       help='Number of intermediate frames (default: 50)')
    parser.add_argument('--strength', type=int, default=10,
                       help='Maximum perturbation strength (default: 10)')
    parser.add_argument('--attempts', type=int, default=50,
                       help='Random attempts per strength level (default: 50)')
    parser.add_argument('--threshold', type=float, default=0.01,
                       help='Early stopping threshold (default: 0.01)')
    
    # Matching parameters (for merge/split scenarios)
    parser.add_argument('--merge-step', type=int, default=15,
                       help='Frame number where merge occurs (default: 15)')
    parser.add_argument('--split-step', type=int, default=40,
                       help='Frame number where split occurs (default: 40)')
    
    # Output
    parser.add_argument('--output', type=str, default=None,
                       help='Output directory (default: Results/<source>_to_<target>/<constraint>)')
    parser.add_argument('--save-csv', action='store_true',
                       help='Save frame data as CSV files')
    
    return parser.parse_args()


def create_matcher_and_interpolator(source: ScatterPlot, target: ScatterPlot, args):
    """
    Create appropriate matcher and interpolator based on point counts.
    
    Returns:
        Tuple of (interpolator, scenario_description)
    """
    print("\n" + "="*70)
    print("MATCHING & INTERPOLATION")
    print("="*70)
    
    if source.n_points == target.n_points:
        # Equal cardinality - one-to-one matching
        print(f"Scenario: EQUAL ({source.n_points} → {target.n_points})")
        matcher = HungarianMatcher()
        mapping = matcher.match(source, target)
        print(f"  ✓ Matched {len(mapping.one_to_one)} point pairs")
        
        interpolator = Interpolator(source, target, mapping)
        scenario = "equal"
        
    elif source.n_points < target.n_points:
        # Split scenario - points increase
        print(f"Scenario: SPLIT ({source.n_points} → {target.n_points})")
        print(f"  Points to add: {target.n_points - source.n_points}")
        
        matcher = SplitMatcher(random_state=42)
        mapping = matcher.match(source, target)
        print(f"  ✓ Created {len(matcher.cluster_centroids)} clusters")
        
        interpolator = SplitInterpolator(
            initial=source,
            final=target,
            matcher=matcher,
            split_step=args.split_step
        )
        scenario = f"split"
        print(f"  Split occurs at frame {args.split_step}")
        
    else:  # source.n_points > target.n_points
        # Merge scenario - points decrease
        print(f"Scenario: MERGE ({source.n_points} → {target.n_points})")
        print(f"  Points to merge: {source.n_points - target.n_points}")
        
        matcher = ClusterMatcher(random_state=42)
        mapping = matcher.match(source, target)
        print(f"  ✓ Created {len(matcher.cluster_centroids)} clusters")
        
        interpolator = MergeInterpolator(
            initial=source,
            final=target,
            matcher=matcher,
            merge_step=args.merge_step
        )
        scenario = f"merge"
        print(f"  Merge occurs at frame {args.merge_step}")
    
    return interpolator, scenario


def run_statistical_perturbation(interpolator, source, target, args, output_dir):
    """Run statistical perturbation pipeline."""
    print("\n" + "="*70)
    print("STATISTICAL PERTURBATION")
    print("="*70)
    print("Metrics: Mean X/Y, Std Dev X/Y, Correlation")
    
    # Create perturbation engine
    perturber = StatisticalPerturbation(
        max_strength=args.strength,
        n_attempts_per_strength=args.attempts,
        early_stop_threshold=args.threshold,
        random_state=42
    )
    
    # Process frames
    interpolated_frames, perturbed_frames, metrics_history = \
        perturber.process_frames_with_interpolator(
            interpolator=interpolator,
            initial=source,
            final=target,
            n_frames=args.frames
        )
    
    # Save results
    print("\n" + "="*70)
    print("SAVING RESULTS")
    print("="*70)
    
    recorder = PerturbationRecorder(output_dir)
    
    # Compute statistics for error breakdown
    stat_calc = StatisticalConstraint()
    source_stats = stat_calc.calculate(source)
    target_stats = stat_calc.calculate(target)
    
    # Save metrics
    recorder.save_metrics_csv(metrics_history, args.frames)
    print("  ✓ Saved error metrics")
    
    # Save comparison plots
    recorder.plot_metric_comparisons(metrics_history)
    print("  ✓ Saved comparison plots")
    
    # Save frame visualizations
    recorder.save_frame_visualizations(interpolated_frames, perturbed_frames)
    print("  ✓ Saved frame visualizations")
    
    # Save CSV frames if requested
    if args.save_csv:
        recorder.save_frames_csv(interpolated_frames, perturbed_frames)
        print("  ✓ Saved CSV frame data")
    
    # Save error breakdown
    recorder.save_detailed_error_breakdown(
        metrics_history,
        source_stats,
        target_stats
    )
    print("  ✓ Saved error breakdown")
    
    # Generate summary
    recorder.generate_summary(metrics_history, f"{args.source}_to_{args.target}")
    print("  ✓ Saved summary report")
    
    return interpolated_frames, perturbed_frames, metrics_history


def main():
    """Main pipeline execution."""
    args = parse_args()
    
    print("="*70)
    print(f"DATASET TRANSITION: {args.source} -> {args.target}")
    print("="*70)
    print(f"Constraint: {args.constraint.upper()}")
    print(f"Frames: {args.frames}")
    print(f"Max Strength: {args.strength}")
    print(f"Attempts/Strength: {args.attempts}")
    
    # Set output directory
    if args.output is None:
        args.output = f"Results/{args.source}_to_{args.target}/{args.constraint}"
    
    # Step 1: Load datasets
    print("\n" + "="*70)
    print("LOADING DATASETS")
    print("="*70)
    
    try:
        source = ScatterPlot.from_csv(f"data/{args.source}.csv")
        target = ScatterPlot.from_csv(f"data/{args.target}.csv")
        print(f"  Source: {source}")
        print(f"  Target: {target}")
    except FileNotFoundError as e:
        print(f"Error: Dataset not found - {e}")
        print(f"Available datasets: {list(Path('data').glob('*.csv'))}")
        sys.exit(1)
    
    # Step 2: Create matcher and interpolator
    interpolator, scenario = create_matcher_and_interpolator(source, target, args)
    
    # Step 3: Apply perturbation based on constraint type
    if args.constraint == 'stat':
        interpolated, perturbed, metrics = run_statistical_perturbation(
            interpolator, source, target, args, args.output
        )
    
    elif args.constraint == 'topo':
        print("\nTopological perturbation not yet implemented in unified script.")
        print("Use generate_topo_perturbation.py for now.")
        sys.exit(1)
    
    elif args.constraint == 'density':
        print("\nDensity perturbation not yet implemented.")
        sys.exit(1)
    
    # Step 4: Print final summary
    print("\n" + "="*70)
    print("PIPELINE COMPLETE!")
    print("="*70)
    print(f"Output: {args.output}/")
    print(f"Scenario: {scenario}")
    print(f"Total frames: {args.frames + 1}")
    print(f"\nGenerated:")
    print(f"  • Metrics: {args.output}/metrics/")
    print(f"  • Plots: {args.output}/plots/")
    print(f"  • Frames: {args.output}/frames/")
    if args.save_csv:
        print(f"  • CSV Data: {args.output}/frames_csv/")
    print(f"  • Summary: {args.output}/summary.txt")
    print("="*70)


if __name__ == "__main__":
    main()
