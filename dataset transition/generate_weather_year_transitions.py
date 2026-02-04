"""
Statistical perturbation pipeline for weather dataset year-to-year transitions.

Generates smooth statistical transitions using incremental perturbation for 5 features:
- mean_x, mean_y (Temperature and Humidity means)
- std_x, std_y (Temperature and Humidity standard deviations)
- correlation

Creates separate transitions for consecutive years:
- 2006 → 2007
- 2007 → 2008
- 2008 → 2009
... and so on

Usage:
    python generate_weather_year_transitions.py [options]

Examples:
    python generate_weather_year_transitions.py
    python generate_weather_year_transitions.py --n-frames 100 --years 2006 2007 2008
    python generate_weather_year_transitions.py --start-year 2006 --end-year 2010
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Tuple, List

from core.data_structures import ScatterPlot, DataPoint
from matching.matcher import HungarianMatcher
from interpolation.interpolator import Interpolator
from perturbation.statistical import StatisticalPerturbation
from perturbation.recorder import PerturbationRecorder


def load_weather_data(year: int, temperature_col: str = 'Temperature (C)', 
                      humidity_col: str = 'Humidity') -> ScatterPlot:
    """
    Load weather dataset for a specific year and create a ScatterPlot.
    
    Args:
        year: Year to load (e.g., 2006, 2007)
        temperature_col: Name of temperature column (default: 'Temperature (C)')
        humidity_col: Name of humidity column (default: 'Humidity')
    
    Returns:
        ScatterPlot with temperature as x and humidity as y
    """
    csv_path = f"Weather Data/weatherHistory_{year}_200_samples.csv"
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: Could not find {csv_path}")
        print("Please ensure the weather dataset is in the Weather Data folder.")
        sys.exit(1)
    
    # Try to find temperature and humidity columns (case-insensitive)
    df_cols_lower = {col.lower(): col for col in df.columns}
    
    temp_col = None
    humid_col = None
    
    # Find temperature column
    for pattern in ['temperature', 'temp']:
        for col_lower, col_original in df_cols_lower.items():
            if pattern in col_lower and 'c' in col_lower:
                temp_col = col_original
                break
        if temp_col:
            break
    
    # Find humidity column
    for pattern in ['humidity', 'humid']:
        for col_lower, col_original in df_cols_lower.items():
            if pattern in col_lower:
                humid_col = col_original
                break
        if humid_col:
            break
    
    if not temp_col or not humid_col:
        print(f"Error: Could not find temperature or humidity columns in {csv_path}")
        print(f"Available columns: {list(df.columns)}")
        sys.exit(1)
    
    # Create scatter plot (temperature, humidity)
    points = []
    for idx, row in df.iterrows():
        x = row[temp_col]
        y = row[humid_col]
        point = DataPoint(x=x, y=y, id=idx)
        points.append(point)
    
    plot = ScatterPlot(points=points, name=f"weather_{year}")
    
    print(f"  Loaded {year} data: {len(points)} samples")
    print(f"    Temperature ({temp_col}): mean={np.mean([p.x for p in points]):.2f}, "
          f"std={np.std([p.x for p in points]):.2f}")
    print(f"    Humidity ({humid_col}): mean={np.mean([p.y for p in points]):.2f}, "
          f"std={np.std([p.y for p in points]):.2f}")
    
    return plot


def get_available_years() -> List[int]:
    """
    Scan Weather Data folder for available years.
    
    Returns:
        Sorted list of available years
    """
    weather_dir = Path("Weather Data")
    if not weather_dir.exists():
        print("Error: Weather Data folder not found")
        sys.exit(1)
    
    years = []
    for file in weather_dir.glob("weatherHistory_*_200_samples.csv"):
        try:
            year = int(file.stem.split('_')[1])
            years.append(year)
        except (ValueError, IndexError):
            continue
    
    return sorted(years)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Generate statistically smooth transitions for weather year-to-year data'
    )
    parser.add_argument('--n-frames', type=int, default=50, 
                       help='Number of frames per transition (default: 50)')
    parser.add_argument('--max-strength', type=int, default=10, 
                       help='Max perturbation strength (default: 10)')
    parser.add_argument('--n-attempts', type=int, default=50, 
                       help='Attempts per strength (default: 50)')
    parser.add_argument('--threshold', type=float, default=0.01, 
                       help='Early stop threshold (default: 0.01)')
    parser.add_argument('--output-dir', type=str, default=None, 
                       help='Output directory (default: Results/weather_transitions)')
    parser.add_argument('--start-year', type=int, default=None,
                       help='Start from this year (default: earliest available)')
    parser.add_argument('--end-year', type=int, default=None,
                       help='End at this year (default: latest available)')
    parser.add_argument('--years', type=int, nargs='+', default=None,
                       help='Specific years to process (e.g., --years 2006 2007 2008)')
    
    return parser.parse_args()


def process_year_transition(year_from: int, year_to: int, args, 
                           base_output_dir: Path) -> None:
    """
    Process a single year-to-year transition.
    
    Args:
        year_from: Starting year
        year_to: Target year
        args: Command line arguments
        base_output_dir: Base output directory path
    """
    print("\n" + "=" * 70)
    print(f"Processing Transition: {year_from} → {year_to}")
    print("=" * 70)
    
    # Step 1: Load data for both years
    print(f"\n1. Loading weather data...")
    initial = load_weather_data(year_from)
    final = load_weather_data(year_to)
    
    # Step 2: Create interpolator
    print("\n2. Creating interpolator...")
    print("   Scenario: EQUAL CARDINALITY (same sample count, different year)")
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
        n_frames=args.n_frames
    )
    
    # Step 5: Save results
    transition_name = f"{year_from}_to_{year_to}"
    output_dir = base_output_dir / transition_name
    print(f"\n5. Saving results to {output_dir}...")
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
    plt.title(f'Statistical Distance Progression\nWeather: {year_from} → {year_to}', fontsize=14)
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_file, dpi=150)
    plt.close()
    
    print(f"      ✓ Saved plot to {plot_file}")
    
    # Plot individual features
    print("   Creating individual feature plots...")
    features = ['mean_x', 'mean_y', 'std_x', 'std_y', 'correlation']
    feature_labels = ['Mean Temperature', 'Mean Humidity', 'Std Dev Temperature', 'Std Dev Humidity', 'Correlation']
    
    for feat, label in zip(features, feature_labels):
        plt.figure(figsize=(10, 6))
        
        pure_values = [m[feat] for m in metrics_history['pure_metrics']]
        perturbed_values = [m[feat] for m in metrics_history['perturbed_metrics']]
        
        plt.plot(frames, pure_values, 'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        plt.plot(frames, perturbed_values, 'r-', linewidth=2, label='Perturbed', alpha=0.7)
        
        plt.xlabel('Frame', fontsize=12)
        plt.ylabel(label, fontsize=12)
        plt.title(f'{label} Progression\nWeather: {year_from} → {year_to}', fontsize=14)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        feat_plot = perturbed_dir / 'plots' / f'{feat}_progression.png'
        plt.savefig(feat_plot, dpi=150)
        plt.close()
    
    print(f"      ✓ Saved feature plots to {plot_file.parent}")
    
    print(f"\n✓ Transition {year_from} → {year_to} complete!")


def main():
    """Main pipeline."""
    args = parse_args()
    
    # Configuration
    base_output_dir = Path(args.output_dir or "Results/weather_transitions")
    
    print("=" * 70)
    print("Statistical Perturbation Pipeline: Weather Year Transitions")
    print("=" * 70)
    print("Attributes: Temperature (X-axis) and Humidity (Y-axis)")
    print("Features: mean_x, mean_y, std_x, std_y, correlation")
    print(f"Frames per transition: {args.n_frames}")
    
    # Get available years
    available_years = get_available_years()
    print(f"\nAvailable years: {available_years}")
    
    # Determine which years to process
    if args.years:
        years_to_process = sorted(args.years)
    else:
        start = args.start_year or min(available_years)
        end = args.end_year or max(available_years)
        years_to_process = [y for y in available_years if start <= y <= end]
    
    # Validate years
    for year in years_to_process:
        if year not in available_years:
            print(f"Error: Year {year} not found in Weather Data folder")
            sys.exit(1)
    
    # Create year pairs for transitions
    year_pairs = []
    for i in range(len(years_to_process) - 1):
        year_pairs.append((years_to_process[i], years_to_process[i + 1]))
    
    if not year_pairs:
        print("Error: Need at least 2 years to create transitions")
        sys.exit(1)
    
    print(f"\nTransitions to process: {len(year_pairs)}")
    for year_from, year_to in year_pairs:
        print(f"  - {year_from} → {year_to}")
    
    # Process each transition
    for idx, (year_from, year_to) in enumerate(year_pairs, 1):
        print(f"\n\n{'#' * 70}")
        print(f"TRANSITION {idx}/{len(year_pairs)}")
        print(f"{'#' * 70}")
        
        try:
            process_year_transition(year_from, year_to, args, base_output_dir)
        except Exception as e:
            print(f"\n✗ Error processing {year_from} → {year_to}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    print("\n\n" + "=" * 70)
    print("All Transitions Complete!")
    print(f"Results saved to: {base_output_dir}")
    print("=" * 70)
    
    # Summary
    print("\nSummary:")
    print(f"  Processed transitions: {len(year_pairs)}")
    print(f"  Frames per transition: {args.n_frames}")
    print(f"  Output directory: {base_output_dir}")
    print("\nNext steps:")
    print("  - Review individual transitions in Results/weather_transitions/")
    print("  - Check metrics in each transition's perturbed/metrics/ folder")
    print("  - View visualizations in each transition's perturbed/plots/ folder")


if __name__ == "__main__":
    main()
