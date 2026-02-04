"""
Topological perturbation pipeline for weather dataset year-to-year transitions.

Generates smooth topological transitions using incremental perturbation for:
- H0 Wasserstein (connected components)
- H1 Wasserstein (loops/holes)
- H0 Bottleneck (connected components)
- H1 Bottleneck (loops/holes)

Creates separate transitions for consecutive years:
- 2006 → 2007
- 2007 → 2008
- 2008 → 2009
... and so on

Usage:
    python generate_weather_topo_transitions.py [options]

Examples:
    python generate_weather_topo_transitions.py
    python generate_weather_topo_transitions.py --n-frames 100 --years 2006 2007 2008
    python generate_weather_topo_transitions.py --start-year 2006 --end-year 2010
"""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import List
import csv
import matplotlib.pyplot as plt

from core.data_structures import ScatterPlot, DataPoint
from matching.matcher import HungarianMatcher
from interpolation.interpolator import Interpolator
from perturbation.topological import TopologicalPerturbation
from perturbation.recorder import PerturbationRecorder


def load_weather_data(year: int) -> ScatterPlot:
    """
    Load weather dataset for a specific year and create a ScatterPlot.
    
    Args:
        year: Year to load (e.g., 2006, 2007)
    
    Returns:
        ScatterPlot with temperature as x and humidity as y
    """
    csv_path = f"Weather Data/weatherHistory_{year}_200_samples.csv"
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: Could not find {csv_path}")
        sys.exit(1)
    
    # Find temperature and humidity columns (case-insensitive)
    df_cols_lower = {col.lower(): col for col in df.columns}
    
    temp_col = None
    humid_col = None
    
    for pattern in ['temperature', 'temp']:
        for col_lower, col_original in df_cols_lower.items():
            if pattern in col_lower and 'c' in col_lower:
                temp_col = col_original
                break
        if temp_col:
            break
    
    for pattern in ['humidity', 'humid']:
        for col_lower, col_original in df_cols_lower.items():
            if pattern in col_lower:
                humid_col = col_original
                break
        if humid_col:
            break
    
    if not temp_col or not humid_col:
        print(f"Error: Could not find temperature or humidity columns")
        sys.exit(1)
    
    # Create scatter plot
    points = []
    for idx, row in df.iterrows():
        x = row[temp_col]
        y = row[humid_col]
        point = DataPoint(x=x, y=y, id=idx)
        points.append(point)
    
    plot = ScatterPlot(points=points, name=f"weather_{year}")
    
    print(f"  Loaded {year} data: {len(points)} samples")
    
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
        description='Generate topologically smooth transitions for weather year-to-year data'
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
                       help='Output directory (default: Results/weather_transitions_topo)')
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
    Process a single year-to-year transition with topological perturbation.
    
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
    print("   Scenario: EQUAL CARDINALITY (same sample count)")
    matcher = HungarianMatcher()
    mapping = matcher.match(initial, final)
    print(f"   Matched {len(mapping.one_to_one)} point pairs")
    
    interpolator = Interpolator(initial, final, mapping)
    
    # Step 3: Define topological metrics
    topo_metrics = [
        ('wasserstein', 0, 'H0_wasserstein'),
        ('wasserstein', 1, 'H1_wasserstein'),
        ('bottleneck', 0, 'H0_bottleneck'),
        ('bottleneck', 1, 'H1_bottleneck')
    ]
    
    print("\n3. Processing topological perturbations...")
    print(f"   Metrics: H0/H1 × (Wasserstein + Bottleneck) = 4 variants")
    
    # Generate baseline interpolation once
    print("\n   Generating baseline interpolation...")
    baseline_frames = list(interpolator.generate_frames(args.n_frames))
    print(f"   Generated {len(baseline_frames)} baseline frames")
    
    # Store results
    all_results = {}
    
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
            n_frames=args.n_frames
        )
        
        # Store results
        all_results[metric_name] = {
            'frames': perturbed_frames,
            'metrics': metrics
        }
    
    # Step 4: Save results (without visualizations)
    transition_name = f"{year_from}_to_{year_to}"
    output_dir = base_output_dir / transition_name
    print(f"\n4. Saving results to {output_dir}...")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save baseline CSV frames only
    print("   Saving baseline frames (CSV only)...")
    baseline_dir = output_dir / "baseline"
    recorder_baseline = PerturbationRecorder(str(baseline_dir))
    recorder_baseline.save_frames_csv(baseline_frames, baseline_frames)
    print(f"      ✓ Saved {len(baseline_frames)} baseline CSV frames")
    
    # Save each topological perturbation variant
    for metric_name, result in all_results.items():
        print(f"\n   Saving {metric_name}...")
        metric_dir = output_dir / metric_name
        
        recorder = PerturbationRecorder(str(metric_dir))
        
        # Save CSV frames only (skip visualizations for now)
        recorder.save_frames_csv(baseline_frames, result['frames'])
        print(f"      ✓ Saved {len(result['frames'])} perturbed CSV frames")
        
        # Save metrics
        metrics_file = metric_dir / 'metrics' / 'topo_error.csv'
        metrics_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(metrics_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['frame', 'ideal_target_distance', 'pure_interpolation_distance', 
                           'perturbed_distance', 'strength_used', 
                           'pure_deviation_from_ideal', 'perturbed_deviation_from_ideal',
                           'abs_pure_deviation', 'abs_perturbed_deviation'])
            
            for i in range(len(result['metrics']['pure_interpolated_errors'])):
                ideal_target = result['metrics']['ideal_target_errors'][i]
                pure_dist = result['metrics']['pure_interpolated_errors'][i]
                perturb_dist = result['metrics']['perturbed_errors'][i]
                strength = result['metrics']['strength_used'][i]
                
                pure_deviation = pure_dist - ideal_target
                perturb_deviation = perturb_dist - ideal_target
                abs_pure_dev = abs(pure_deviation)
                abs_perturb_dev = abs(perturb_deviation)
                
                writer.writerow([i, ideal_target, pure_dist, perturb_dist, strength, 
                               pure_deviation, perturb_deviation, abs_pure_dev, abs_perturb_dev])
        
        print(f"      ✓ Saved metrics to {metrics_file}")
        
        # Plot distance progression
        plot_file = metric_dir / 'plots' / 'distance_progression.png'
        plot_file.parent.mkdir(parents=True, exist_ok=True)
        
        frames = list(range(len(result['metrics']['pure_interpolated_errors'])))
        
        plt.figure(figsize=(10, 6))
        plt.plot(frames, result['metrics']['ideal_target_errors'], 'k--', 
                linewidth=2, label='Ideal Target', alpha=0.7)
        plt.plot(frames, result['metrics']['pure_interpolated_errors'], 'b-', 
                linewidth=2, label='Pure Interpolation', alpha=0.7)
        plt.plot(frames, result['metrics']['perturbed_errors'], 'r-', 
                linewidth=2, label='Perturbed', alpha=0.7)
        
        plt.xlabel('Frame', fontsize=12)
        plt.ylabel(f'Distance from Initial ({metric_name})', fontsize=12)
        plt.title(f'Topological Distance Progression\nWeather: {year_from} → {year_to} ({metric_name})', 
                 fontsize=14)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(plot_file, dpi=150)
        plt.close()
        
        print(f"      ✓ Saved plot to {plot_file}")
    
    print(f"\n✓ Transition {year_from} → {year_to} complete!")
    print(f"   Generated 4 topological variants: {', '.join(all_results.keys())}")


def main():
    """Main pipeline."""
    args = parse_args()
    
    # Configuration
    base_output_dir = Path(args.output_dir or "Results/weather_transitions_topo")
    
    print("=" * 70)
    print("Topological Perturbation Pipeline: Weather Year Transitions")
    print("=" * 70)
    print("Attributes: Temperature (X-axis) and Humidity (Y-axis)")
    print("Topological Metrics: H0/H1 Wasserstein + H0/H1 Bottleneck")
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
    print(f"  Topological variants per transition: 4")
    print(f"  Output directory: {base_output_dir}")
    print("\nGenerated per transition:")
    print("  • baseline/ (CSV frames)")
    print("  • H0_wasserstein/ (CSV frames + metrics)")
    print("  • H1_wasserstein/ (CSV frames + metrics)")
    print("  • H0_bottleneck/ (CSV frames + metrics)")
    print("  • H1_bottleneck/ (CSV frames + metrics)")
    print("\nNote: Scatter plot visualizations skipped for now.")
    print("      Use separate visualization script later if needed.")


if __name__ == "__main__":
    main()
