"""
Statistical perturbation pipeline for breast cancer dataset transitions.

Generates smooth statistical transitions using incremental perturbation for 5 features:
- mean_x, mean_y
- std_x, std_y  
- correlation

Transition: radius_mean/texture_mean → radius_worst/texture_worst

Usage:
    python generate_stat_perturbation_breast_cancer.py [options]

Examples:
    python generate_stat_perturbation_breast_cancer.py
    python generate_stat_perturbation_breast_cancer.py --n-frames 50
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np

from core.data_structures import ScatterPlot, DataPoint
from matching.matcher import HungarianMatcher
from interpolation.interpolator import Interpolator
from perturbation.statistical import StatisticalPerturbation
from perturbation.recorder import PerturbationRecorder


def load_breast_cancer_data():
    """
    Load breast cancer dataset and create two ScatterPlots:
    - Initial: radius_mean vs texture_mean
    - Final: radius_worst vs texture_worst
    
    Returns:
        Tuple of (initial_plot, final_plot)
    """
    csv_path = "Dataset/breast_cancer_wisconsin.csv"
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: Could not find {csv_path}")
        print("Please ensure the breast cancer dataset is in the Dataset folder.")
        sys.exit(1)
    
    # Extract the required columns
    required_cols = ['radius_mean', 'texture_mean', 'radius_worst', 'texture_worst']
    for col in required_cols:
        if col not in df.columns:
            print(f"Error: Column '{col}' not found in dataset")
            print(f"Available columns: {list(df.columns)}")
            sys.exit(1)
    
    # Create initial scatter plot (radius_mean, texture_mean)
    initial_points = []
    for idx, row in df.iterrows():
        x = row['radius_mean']
        y = row['texture_mean']
        point = DataPoint(x=x, y=y, id=idx)
        initial_points.append(point)
    
    initial_plot = ScatterPlot(points=initial_points, name="radius_mean_vs_texture_mean")
    
    # Create final scatter plot (radius_worst, texture_worst)
    final_points = []
    for idx, row in df.iterrows():
        x = row['radius_worst']
        y = row['texture_worst']
        point = DataPoint(x=x, y=y, id=idx)
        final_points.append(point)
    
    final_plot = ScatterPlot(points=final_points, name="radius_worst_vs_texture_worst")
    
    print(f"Loaded breast cancer dataset:")
    print(f"  Total samples: {len(df)}")
    print(f"  Initial: {initial_plot}")
    print(f"  Final: {final_plot}")
    
    return initial_plot, final_plot


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate statistically smooth transitions for breast cancer dataset'
    )
    parser.add_argument('--n-frames', type=int, default=50, help='Number of frames (default: 50)')
    parser.add_argument('--max-strength', type=int, default=10, help='Max perturbation strength (default: 10)')
    parser.add_argument('--n-attempts', type=int, default=50, help='Attempts per strength (default: 50)')
    parser.add_argument('--threshold', type=float, default=0.01, help='Early stop threshold (default: 0.01)')
    parser.add_argument('--output-dir', type=str, default=None, help='Output directory')
    
    return parser.parse_args()


def main():
    """Main pipeline."""
    args = parse_args()
    
    # Configuration
    n_frames = args.n_frames
    base_output_dir = args.output_dir or "Results/breast_cancer_statistical"
    
    print("=" * 70)
    print("Statistical Perturbation Pipeline: Breast Cancer Dataset")
    print("=" * 70)
    print("Transition: radius_mean/texture_mean → radius_worst/texture_worst")
    print("Features: mean_x, mean_y, std_x, std_y, correlation")
    
    # Step 1: Load breast cancer data
    print("\n1. Loading breast cancer dataset...")
    initial, final = load_breast_cancer_data()
    
    # Step 2: Create interpolator
    print("\n2. Creating interpolator...")
    print("   Scenario: EQUAL CARDINALITY (same patients, different features)")
    matcher = HungarianMatcher()
    mapping = matcher.match(initial, final)
    print(f"   Matched {len(mapping.one_to_one)} point pairs")
    
    interpolator = Interpolator(initial, final, mapping)
    
    # Step 3: Initialize statistical perturbation
    print("\n3. Initializing statistical perturbation...")
    stat_perturb = StatisticalPerturbation(
        max_strength=args.max_strength,
        n_attempts_per_strength=args.n_attempts,
        early_stop_threshold=args.threshold,
        random_state=42
    )
    
    # Step 4: Process sequential perturbation
    print("\n4. Processing statistical perturbation...")
    pure_frames, perturbed_frames, metrics_history = stat_perturb.process_sequential_perturbation(
        interpolator=interpolator,
        initial=initial,
        final=final,
        n_frames=n_frames
    )
    
    # Step 5: Save results
    print(f"\n5. Saving results to {base_output_dir}...")
    output_dir = Path(base_output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save baseline frames
    print("   Saving baseline frames...")
    baseline_dir = output_dir / "baseline"
    recorder_baseline = PerturbationRecorder(str(baseline_dir))
    recorder_baseline.save_frame_visualizations(pure_frames, pure_frames)
    recorder_baseline.save_frames_csv(pure_frames, pure_frames)
    
    # Save perturbed frames
    print("   Saving perturbed frames...")
    perturbed_dir = output_dir / "perturbed"
    recorder_perturbed = PerturbationRecorder(str(perturbed_dir))
    recorder_perturbed.save_frame_visualizations(pure_frames, perturbed_frames)
    recorder_perturbed.save_frames_csv(pure_frames, perturbed_frames)
    
    # Save metrics
    print("   Saving metrics...")
    import csv
    metrics_file = perturbed_dir / 'metrics' / 'stat_error.csv'
    metrics_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(metrics_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['frame', 'ideal_target_distance', 'pure_interpolation_distance', 
                       'perturbed_distance', 'strength_used', 
                       'pure_deviation_from_ideal', 'perturbed_deviation_from_ideal',
                       'abs_pure_deviation', 'abs_perturbed_deviation'])
        
        for i in range(len(metrics_history['pure_interpolated_errors'])):
            ideal_target = metrics_history['ideal_target_errors'][i]
            pure_dist = metrics_history['pure_interpolated_errors'][i]
            perturb_dist = metrics_history['perturbed_errors'][i]
            strength = metrics_history['strength_used'][i]
            
            pure_deviation = pure_dist - ideal_target
            perturb_deviation = perturb_dist - ideal_target
            abs_pure_dev = abs(pure_deviation)
            abs_perturb_dev = abs(perturb_deviation)
            
            writer.writerow([i, ideal_target, pure_dist, perturb_dist, strength, 
                           pure_deviation, perturb_deviation, abs_pure_dev, abs_perturb_dev])
    
    print(f"      ✓ Saved metrics to {metrics_file}")
    
    # Save detailed statistical metrics for each feature
    print("   Saving detailed feature metrics...")
    features_file = perturbed_dir / 'metrics' / 'feature_values.csv'
    
    with open(features_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['frame', 'type', 'mean_x', 'mean_y', 'std_x', 'std_y', 'correlation'])
        
        for i in range(len(metrics_history['pure_metrics'])):
            # Pure interpolation
            pm = metrics_history['pure_metrics'][i]
            writer.writerow([i, 'pure', pm['mean_x'], pm['mean_y'], pm['std_x'], pm['std_y'], pm['correlation']])
            
            # Perturbed
            ptm = metrics_history['perturbed_metrics'][i]
            writer.writerow([i, 'perturbed', ptm['mean_x'], ptm['mean_y'], ptm['std_x'], ptm['std_y'], ptm['correlation']])
    
    print(f"      ✓ Saved feature metrics to {features_file}")
    
    # Plot distance progression
    print("   Creating distance progression plot...")
    import matplotlib.pyplot as plt
    plot_file = perturbed_dir / 'plots' / 'distance_progression.png'
    plot_file.parent.mkdir(parents=True, exist_ok=True)
    
    frames = list(range(len(metrics_history['pure_interpolated_errors'])))
    
    plt.figure(figsize=(10, 6))
    plt.plot(frames, metrics_history['ideal_target_errors'], 'k--', linewidth=2, label='Ideal Target', alpha=0.7)
    plt.plot(frames, metrics_history['pure_interpolated_errors'], 'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
    plt.plot(frames, metrics_history['perturbed_errors'], 'r-', linewidth=2, label='Perturbed', alpha=0.7)
    
    plt.xlabel('Frame', fontsize=12)
    plt.ylabel('Statistical Distance from Initial', fontsize=12)
    plt.title('Statistical Distance Progression\nBreast Cancer: radius/texture mean → worst', fontsize=14)
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_file, dpi=150)
    plt.close()
    
    print(f"      ✓ Saved plot to {plot_file}")
    
    # Plot individual features
    print("   Creating individual feature plots...")
    features = ['mean_x', 'mean_y', 'std_x', 'std_y', 'correlation']
    feature_labels = ['Mean X', 'Mean Y', 'Std Dev X', 'Std Dev Y', 'Correlation']
    
    for feat, label in zip(features, feature_labels):
        plt.figure(figsize=(10, 6))
        
        pure_values = [m[feat] for m in metrics_history['pure_metrics']]
        perturbed_values = [m[feat] for m in metrics_history['perturbed_metrics']]
        
        plt.plot(frames, pure_values, 'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        plt.plot(frames, perturbed_values, 'r-', linewidth=2, label='Perturbed', alpha=0.7)
        
        plt.xlabel('Frame', fontsize=12)
        plt.ylabel(label, fontsize=12)
        plt.title(f'{label} Progression\nBreast Cancer: radius/texture mean → worst', fontsize=14)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        feat_plot = perturbed_dir / 'plots' / f'{feat}_progression.png'
        plt.savefig(feat_plot, dpi=150)
        plt.close()
    
    print(f"      ✓ Saved feature plots to {plot_file.parent}")

    
    print("\n" + "=" * 70)
    print("Pipeline Complete!")
    print(f"Results saved to: {output_dir}")
    print("=" * 70)


if __name__ == "__main__":
    main()
