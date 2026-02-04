"""
Quantitative Metrics Calculator for TDA Privacy Displacement Results

This script calculates comprehensive quantitative metrics comparing original datasets
with their displaced versions, including topological (Bottleneck & Wasserstein distances),
statistical (mean, std, correlation), and density metrics.

Results are stored in: Quantitative_Results/
"""

import os
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Tuple, List
import csv

from tda_privacy.core import DataLoader
from tda_privacy.analysis import TopologyAnalyzer, StatisticsAnalyzer, DensityAnalyzer
from tda_privacy.metrics import ErrorTracker


def calculate_persistence_distance(pd1, pd2, dim: int = 0) -> Tuple[float, float]:
    """
    Calculate persistence-based distance between two persistence diagrams.
    This is a simplified metric based on total persistence comparison.
    
    Args:
        pd1: First persistence diagram
        pd2: Second persistence diagram
        dim: Homology dimension (0 or 1)
    
    Returns:
        Tuple of (persistence_difference, feature_count_difference)
    """
    # Get the appropriate dimension
    if dim == 0:
        diagram1 = pd1.h0
        diagram2 = pd2.h0
    else:
        diagram1 = pd1.h1
        diagram2 = pd2.h1
    
    # Convert to numpy arrays and filter out infinite values
    d1 = np.array(diagram1)
    d2 = np.array(diagram2)
    
    # Filter finite values
    d1_finite = d1[np.isfinite(d1).all(axis=1)]
    d2_finite = d2[np.isfinite(d2).all(axis=1)]
    
    # Calculate total persistence (sum of death - birth)
    if len(d1_finite) > 0:
        pers1 = np.sum(d1_finite[:, 1] - d1_finite[:, 0])
    else:
        pers1 = 0.0
    
    if len(d2_finite) > 0:
        pers2 = np.sum(d2_finite[:, 1] - d2_finite[:, 0])
    else:
        pers2 = 0.0
    
    # Calculate normalized difference in total persistence
    total = pers1 + pers2
    if total == 0:
        pers_diff = 0.0
    else:
        pers_diff = abs(pers1 - pers2) / total
    
    # Calculate difference in feature count
    count_diff = abs(len(d1_finite) - len(d2_finite))
    
    return pers_diff, count_diff


def calculate_density_mae(density1: np.ndarray, density2: np.ndarray) -> float:
    """
    Calculate Mean Absolute Error between two density maps.
    
    Args:
        density1: First density map
        density2: Second density map
    
    Returns:
        Mean absolute error
    """
    return np.mean(np.abs(density1 - density2))


def process_single_displacement(
    original_file: str,
    displaced_file: str,
    dataset_name: str,
    displacement_pct: float,
    optimization_type: str,
    topology_analyzer: TopologyAnalyzer,
    stats_analyzer: StatisticsAnalyzer,
    density_analyzer: DensityAnalyzer
) -> Dict[str, float]:
    """
    Calculate all metrics for a single original-displaced pair.
    
    Args:
        original_file: Path to original CSV
        displaced_file: Path to displaced CSV
        dataset_name: Name of dataset
        displacement_pct: Displacement percentage
        optimization_type: Type of optimization (topological/statistical/density)
        topology_analyzer: Topology analyzer instance
        stats_analyzer: Statistics analyzer instance
        density_analyzer: Density analyzer instance
    
    Returns:
        Dictionary of metrics
    """
    # Load data
    loader = DataLoader()
    original_data = loader.load_csv(original_file).values
    displaced_data = loader.load_csv(displaced_file).values
    
    print(f"  Processing {dataset_name} ({displacement_pct}% - {optimization_type})...")
    
    # === TOPOLOGICAL METRICS ===
    original_pd = topology_analyzer.compute_persistent_diagram(original_data)
    displaced_pd = topology_analyzer.compute_persistent_diagram(displaced_data)
    
    # Calculate persistence-based distances
    pers_diff_h0, count_diff_h0 = calculate_persistence_distance(original_pd, displaced_pd, dim=0)
    pers_diff_h1, count_diff_h1 = calculate_persistence_distance(original_pd, displaced_pd, dim=1)
    
    # Also use the built-in bottleneck approximation
    bottleneck_approx = topology_analyzer.calculate_bottleneck_distance(original_pd, displaced_pd)
    
    # === STATISTICAL METRICS ===
    original_stats = stats_analyzer.compute_statistical_properties(original_data)
    displaced_stats = stats_analyzer.compute_statistical_properties(displaced_data)
    
    # === DENSITY METRICS ===
    original_density = density_analyzer.compute_density_map(original_data)
    displaced_density = density_analyzer.compute_density_map(displaced_data)
    
    density_mae = calculate_density_mae(original_density, displaced_density)
    
    # === DISPLACEMENT METRICS ===
    displacement_vectors = displaced_data - original_data
    displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
    
    # Calculate scale
    x_span = np.max(original_data[:, 0]) - np.min(original_data[:, 0])
    y_span = np.max(original_data[:, 1]) - np.min(original_data[:, 1])
    scale = min(x_span, y_span)
    
    displacement_percentages = (displacement_magnitudes / scale) * 100
    
    # Compile metrics
    metrics = {
        'dataset_name': dataset_name,
        'displacement_pct': displacement_pct,
        'optimization_type': optimization_type,
        
        # Topological metrics
        'persistence_diff_h0': pers_diff_h0,
        'persistence_diff_h1': pers_diff_h1,
        'feature_count_diff_h0': count_diff_h0,
        'feature_count_diff_h1': count_diff_h1,
        'bottleneck_approximation': bottleneck_approx,
        'h0_cycles_original': len(original_pd.h0),
        'h0_cycles_displaced': len(displaced_pd.h0),
        'h1_cycles_original': len(original_pd.h1),
        'h1_cycles_displaced': len(displaced_pd.h1),
        
        # Statistical metrics - Original
        'original_mean_x': original_stats.x_mean,
        'original_mean_y': original_stats.y_mean,
        'original_std_x': original_stats.x_std,
        'original_std_y': original_stats.y_std,
        'original_correlation': original_stats.correlation,
        
        # Statistical metrics - Displaced
        'displaced_mean_x': displaced_stats.x_mean,
        'displaced_mean_y': displaced_stats.y_mean,
        'displaced_std_x': displaced_stats.x_std,
        'displaced_std_y': displaced_stats.y_std,
        'displaced_correlation': displaced_stats.correlation,
        
        # Statistical changes
        'delta_mean_x': displaced_stats.x_mean - original_stats.x_mean,
        'delta_mean_y': displaced_stats.y_mean - original_stats.y_mean,
        'delta_std_x': displaced_stats.x_std - original_stats.x_std,
        'delta_std_y': displaced_stats.y_std - original_stats.y_std,
        'delta_correlation': displaced_stats.correlation - original_stats.correlation,
        
        # Density metrics
        'density_mae': density_mae,
        'original_density_sum': np.sum(original_density),
        'displaced_density_sum': np.sum(displaced_density),
        'delta_density_sum': np.sum(displaced_density) - np.sum(original_density),
        
        # Displacement metrics
        'displacement_mean': np.mean(displacement_percentages),
        'displacement_median': np.median(displacement_percentages),
        'displacement_std': np.std(displacement_percentages),
        'displacement_min': np.min(displacement_percentages),
        'displacement_max': np.max(displacement_percentages),
        
        # Data size
        'n_points': len(original_data)
    }
    
    return metrics


def scan_results_directory(results_dir: str = "results") -> List[Dict[str, str]]:
    """
    Scan results directory and identify all displacement files.
    
    Args:
        results_dir: Results directory path
    
    Returns:
        List of dictionaries with file information
    """
    files_to_process = []
    
    # Scan displacement folders
    for item in os.listdir(results_dir):
        if item.startswith("displacement_") and os.path.isdir(os.path.join(results_dir, item)):
            displacement_pct = float(item.replace("displacement_", "").replace("%", ""))
            displacement_dir = os.path.join(results_dir, item)
            
            # Scan CSV files in this displacement folder
            for csv_file in os.listdir(displacement_dir):
                if csv_file.endswith(".csv"):
                    # Parse filename: <dataset>_<pct>%_<type>.csv
                    parts = csv_file.replace(".csv", "").split("_")
                    
                    # Find optimization type (last part should be topological/statistical/density)
                    if parts[-1] in ['topological', 'statistical', 'density']:
                        optimization_type = parts[-1]
                        # Everything before the displacement percentage is the dataset name
                        # Remove the percentage part and type part
                        dataset_name = "_".join(parts[:-2])  # Remove last 2 parts (pct% and type)
                        
                        files_to_process.append({
                            'dataset_name': dataset_name,
                            'displacement_pct': displacement_pct,
                            'optimization_type': optimization_type,
                            'displaced_file': os.path.join(displacement_dir, csv_file)
                        })
    
    return files_to_process


def find_original_file(dataset_name: str, data_dir: str = "data") -> str:
    """
    Find the original CSV file for a dataset.
    
    Args:
        dataset_name: Name of the dataset
        data_dir: Data directory path
    
    Returns:
        Path to original CSV file
    """
    original_file = os.path.join(data_dir, f"{dataset_name}.csv")
    
    if not os.path.exists(original_file):
        raise FileNotFoundError(f"Original file not found: {original_file}")
    
    return original_file


def save_metrics_to_csv(all_metrics: List[Dict], output_file: str):
    """
    Save all metrics to a CSV file.
    
    Args:
        all_metrics: List of metric dictionaries
        output_file: Output CSV file path
    """
    if not all_metrics:
        print("No metrics to save!")
        return
    
    # Get all column names from first entry
    columns = list(all_metrics[0].keys())
    
    # Write to CSV
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(all_metrics)
    
    print(f"\n✓ Saved {len(all_metrics)} metric entries to: {output_file}")


def save_individual_text_reports(all_metrics: List[Dict], output_dir: str):
    """
    Save individual text report for each dataset-displacement-type combination.
    
    Args:
        all_metrics: List of metric dictionaries
        output_dir: Output directory for text reports
    """
    if not all_metrics:
        print("No metrics to save!")
        return
    
    # Create text_reports subdirectory
    text_reports_dir = os.path.join(output_dir, "text_reports")
    os.makedirs(text_reports_dir, exist_ok=True)
    
    print(f"\nGenerating individual text reports...")
    
    # Group by dataset
    datasets = {}
    for metric in all_metrics:
        dataset_name = metric['dataset_name']
        if dataset_name not in datasets:
            datasets[dataset_name] = []
        datasets[dataset_name].append(metric)
    
    # Create report for each dataset
    for dataset_name, dataset_metrics in datasets.items():
        # Sort by displacement percentage and optimization type
        dataset_metrics_sorted = sorted(
            dataset_metrics, 
            key=lambda x: (x['displacement_pct'], x['optimization_type'])
        )
        
        # Create text report
        report_file = os.path.join(text_reports_dir, f"{dataset_name}_metrics.txt")
        
        with open(report_file, 'w', encoding='utf-8') as f:
            # Header
            f.write("=" * 80 + "\n")
            f.write(f"QUANTITATIVE METRICS REPORT: {dataset_name.upper()}\n")
            f.write("=" * 80 + "\n\n")
            
            # Group by displacement percentage
            displacements = {}
            for m in dataset_metrics_sorted:
                disp_pct = m['displacement_pct']
                if disp_pct not in displacements:
                    displacements[disp_pct] = []
                displacements[disp_pct].append(m)
            
            # Write each displacement section
            for disp_pct, disp_metrics in sorted(displacements.items()):
                f.write("-" * 80 + "\n")
                f.write(f"DISPLACEMENT: {disp_pct}%\n")
                f.write("-" * 80 + "\n\n")
                
                # Write each optimization type
                for m in sorted(disp_metrics, key=lambda x: x['optimization_type']):
                    opt_type = m['optimization_type'].upper()
                    
                    f.write(f"### {opt_type} OPTIMIZATION ###\n\n")
                    
                    # Topological Metrics
                    f.write("TOPOLOGICAL METRICS:\n")
                    f.write(f"  Persistence Difference H0:    {m['persistence_diff_h0']:.6f}\n")
                    f.write(f"  Persistence Difference H1:    {m['persistence_diff_h1']:.6f}\n")
                    f.write(f"  Feature Count Diff H0:        {m['feature_count_diff_h0']:.0f}\n")
                    f.write(f"  Feature Count Diff H1:        {m['feature_count_diff_h1']:.0f}\n")
                    f.write(f"  Bottleneck Approximation:     {m['bottleneck_approximation']:.6f}\n")
                    f.write(f"  H0 Cycles (Original):         {m['h0_cycles_original']}\n")
                    f.write(f"  H0 Cycles (Displaced):        {m['h0_cycles_displaced']}\n")
                    f.write(f"  H1 Cycles (Original):         {m['h1_cycles_original']}\n")
                    f.write(f"  H1 Cycles (Displaced):        {m['h1_cycles_displaced']}\n")
                    f.write("\n")
                    
                    # Statistical Metrics - Original
                    f.write("STATISTICAL METRICS (Original):\n")
                    f.write(f"  Mean X:                       {m['original_mean_x']:.4f}\n")
                    f.write(f"  Mean Y:                       {m['original_mean_y']:.4f}\n")
                    f.write(f"  Std Dev X:                    {m['original_std_x']:.4f}\n")
                    f.write(f"  Std Dev Y:                    {m['original_std_y']:.4f}\n")
                    f.write(f"  Correlation:                  {m['original_correlation']:.4f}\n")
                    f.write("\n")
                    
                    # Statistical Metrics - Displaced
                    f.write("STATISTICAL METRICS (Displaced):\n")
                    f.write(f"  Mean X:                       {m['displaced_mean_x']:.4f}\n")
                    f.write(f"  Mean Y:                       {m['displaced_mean_y']:.4f}\n")
                    f.write(f"  Std Dev X:                    {m['displaced_std_x']:.4f}\n")
                    f.write(f"  Std Dev Y:                    {m['displaced_std_y']:.4f}\n")
                    f.write(f"  Correlation:                  {m['displaced_correlation']:.4f}\n")
                    f.write("\n")
                    
                    # Statistical Changes
                    f.write("STATISTICAL CHANGES (Δ = Displaced - Original):\n")
                    f.write(f"  Δ Mean X:                     {m['delta_mean_x']:+.4f}\n")
                    f.write(f"  Δ Mean Y:                     {m['delta_mean_y']:+.4f}\n")
                    f.write(f"  Δ Std Dev X:                  {m['delta_std_x']:+.4f}\n")
                    f.write(f"  Δ Std Dev Y:                  {m['delta_std_y']:+.4f}\n")
                    f.write(f"  Δ Correlation:                {m['delta_correlation']:+.4f}\n")
                    f.write("\n")
                    
                    # Density Metrics
                    f.write("DENSITY METRICS:\n")
                    f.write(f"  Density MAE:                  {m['density_mae']:.6f}\n")
                    f.write(f"  Original Density Sum:         {m['original_density_sum']:.2f}\n")
                    f.write(f"  Displaced Density Sum:        {m['displaced_density_sum']:.2f}\n")
                    f.write(f"  Δ Density Sum:                {m['delta_density_sum']:+.2f}\n")
                    f.write("\n")
                    
                    # Displacement Metrics
                    f.write("DISPLACEMENT METRICS:\n")
                    f.write(f"  Mean Displacement:            {m['displacement_mean']:.4f}%\n")
                    f.write(f"  Median Displacement:          {m['displacement_median']:.4f}%\n")
                    f.write(f"  Std Dev Displacement:         {m['displacement_std']:.4f}%\n")
                    f.write(f"  Min Displacement:             {m['displacement_min']:.4f}%\n")
                    f.write(f"  Max Displacement:             {m['displacement_max']:.4f}%\n")
                    f.write("\n")
                    
                    # Data Info
                    f.write("DATA INFO:\n")
                    f.write(f"  Number of Points:             {m['n_points']}\n")
                    f.write("\n")
            
            # Summary at the end
            f.write("=" * 80 + "\n")
            f.write("SUMMARY\n")
            f.write("=" * 80 + "\n\n")
            
            # Calculate averages across all displacements
            avg_pers_h1 = np.mean([m['persistence_diff_h1'] for m in dataset_metrics_sorted])
            avg_density_mae = np.mean([m['density_mae'] for m in dataset_metrics_sorted])
            avg_delta_corr = np.mean([abs(m['delta_correlation']) for m in dataset_metrics_sorted])
            
            f.write(f"Average Persistence Diff H1:     {avg_pers_h1:.6f}\n")
            f.write(f"Average Density MAE:             {avg_density_mae:.6f}\n")
            f.write(f"Average |Δ Correlation|:         {avg_delta_corr:.6f}\n")
            f.write("\n")
            
            # Best optimization type for each metric
            best_topo = min(dataset_metrics_sorted, key=lambda x: x['persistence_diff_h1'])
            best_stat = min(dataset_metrics_sorted, key=lambda x: abs(x['delta_correlation']))
            best_dens = min(dataset_metrics_sorted, key=lambda x: x['density_mae'])
            
            f.write("BEST PERFORMING OPTIMIZATION:\n")
            f.write(f"  Topology Preservation:        {best_topo['optimization_type']} ({best_topo['displacement_pct']}%)\n")
            f.write(f"  Statistical Preservation:     {best_stat['optimization_type']} ({best_stat['displacement_pct']}%)\n")
            f.write(f"  Density Preservation:         {best_dens['optimization_type']} ({best_dens['displacement_pct']}%)\n")
    
    print(f"✓ Created {len(datasets)} individual text reports in: {text_reports_dir}/")
    return text_reports_dir


def main():
    """Main execution function."""
    
    print("=" * 80)
    print("QUANTITATIVE METRICS CALCULATOR")
    print("=" * 80)
    
    # Configuration
    results_dir = "results"
    data_dir = "data"
    output_dir = "Quantitative_Results"
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    print(f"\n✓ Output directory: {output_dir}/")
    
    # Initialize analyzers
    print("\nInitializing analyzers...")
    topology_analyzer = TopologyAnalyzer(max_dimension=1)
    stats_analyzer = StatisticsAnalyzer()
    density_analyzer = DensityAnalyzer(grid_size=50)
    print("✓ Analyzers ready")
    
    # Scan results directory
    print(f"\nScanning {results_dir}/ for displacement files...")
    files_to_process = scan_results_directory(results_dir)
    
    if not files_to_process:
        print("ERROR: No displacement files found!")
        return
    
    print(f"✓ Found {len(files_to_process)} displacement files to process")
    
    # Group by displacement percentage and optimization type for summary
    displacement_counts = {}
    for file_info in files_to_process:
        key = f"{file_info['displacement_pct']}% - {file_info['optimization_type']}"
        displacement_counts[key] = displacement_counts.get(key, 0) + 1
    
    print("\nFiles by displacement and type:")
    for key, count in sorted(displacement_counts.items()):
        print(f"  {key}: {count} datasets")
    
    # Process all files
    print("\n" + "=" * 80)
    print("PROCESSING FILES")
    print("=" * 80)
    
    all_metrics = []
    errors = []
    
    for i, file_info in enumerate(files_to_process, 1):
        try:
            # Find original file
            original_file = find_original_file(file_info['dataset_name'], data_dir)
            
            # Calculate metrics
            metrics = process_single_displacement(
                original_file=original_file,
                displaced_file=file_info['displaced_file'],
                dataset_name=file_info['dataset_name'],
                displacement_pct=file_info['displacement_pct'],
                optimization_type=file_info['optimization_type'],
                topology_analyzer=topology_analyzer,
                stats_analyzer=stats_analyzer,
                density_analyzer=density_analyzer
            )
            
            all_metrics.append(metrics)
            
            # Progress update
            if i % 10 == 0:
                print(f"  Progress: {i}/{len(files_to_process)} files processed...")
            
        except Exception as e:
            error_msg = f"{file_info['dataset_name']} ({file_info['displacement_pct']}% - {file_info['optimization_type']}): {str(e)}"
            errors.append(error_msg)
            print(f"  ERROR: {error_msg}")
    
    print(f"\n✓ Processed {len(all_metrics)} files successfully")
    
    if errors:
        print(f"\n⚠ {len(errors)} errors encountered:")
        for error in errors[:5]:  # Show first 5 errors
            print(f"  - {error}")
        if len(errors) > 5:
            print(f"  ... and {len(errors) - 5} more")
    
    # Save results
    print("\n" + "=" * 80)
    print("SAVING RESULTS")
    print("=" * 80)
    
    # Save comprehensive metrics
    comprehensive_file = os.path.join(output_dir, "comprehensive_metrics.csv")
    save_metrics_to_csv(all_metrics, comprehensive_file)
    
    # Generate individual text reports for each dataset
    text_reports_dir = save_individual_text_reports(all_metrics, output_dir)
    
    # Create separate files for each displacement percentage
    displacement_percentages = sorted(set(m['displacement_pct'] for m in all_metrics))
    
    for disp_pct in displacement_percentages:
        disp_metrics = [m for m in all_metrics if m['displacement_pct'] == disp_pct]
        disp_file = os.path.join(output_dir, f"metrics_{disp_pct}pct.csv")
        save_metrics_to_csv(disp_metrics, disp_file)
    
    # Create separate files for each optimization type
    optimization_types = sorted(set(m['optimization_type'] for m in all_metrics))
    
    for opt_type in optimization_types:
        opt_metrics = [m for m in all_metrics if m['optimization_type'] == opt_type]
        opt_file = os.path.join(output_dir, f"metrics_{opt_type}.csv")
        save_metrics_to_csv(opt_metrics, opt_file)
    
    # Create summary statistics
    print("\n" + "=" * 80)
    print("SUMMARY STATISTICS")
    print("=" * 80)
    
    df = pd.DataFrame(all_metrics)
    
    print("\nBy Displacement Percentage:")
    for disp_pct in displacement_percentages:
        df_disp = df[df['displacement_pct'] == disp_pct]
        print(f"\n  {disp_pct}% Displacement:")
        print(f"    Datasets: {len(df_disp['dataset_name'].unique())}")
        print(f"    Avg Persistence Diff H0: {df_disp['persistence_diff_h0'].mean():.6f}")
        print(f"    Avg Persistence Diff H1: {df_disp['persistence_diff_h1'].mean():.6f}")
        print(f"    Avg Bottleneck Approx: {df_disp['bottleneck_approximation'].mean():.6f}")
        print(f"    Avg Density MAE: {df_disp['density_mae'].mean():.6f}")
    
    print("\n" + "=" * 80)
    print("COMPLETE!")
    print("=" * 80)
    
    print(f"\nResults saved to: {output_dir}/")
    print(f"\nCSV Files:")
    print(f"  • comprehensive_metrics.csv - All metrics in one file")
    print(f"  • metrics_<X>pct.csv - Metrics for each displacement percentage")
    print(f"  • metrics_<type>.csv - Metrics for each optimization type")
    print(f"\nText Reports:")
    print(f"  • {text_reports_dir}/")
    print(f"  • Individual .txt files for each dataset (17 files)")
    print(f"  • Easy-to-read format with all metrics organized by displacement")
    
    print(f"\nTotal files generated:")
    print(f"  • {1 + len(displacement_percentages) + len(optimization_types)} CSV files")
    print(f"  • {len(all_metrics) // (len(displacement_percentages) * len(optimization_types))} text report files")


if __name__ == "__main__":
    main()
