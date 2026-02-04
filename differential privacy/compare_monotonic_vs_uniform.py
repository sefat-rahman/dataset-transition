"""
Quick comparison: monotonic_growth vs uniform directions
Shows the dramatic improvement in minimum displacement.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer

def run_comparison(dataset='circle', target=5.0):
    """Run both direction methods and compare displacement statistics."""
    
    results = {}
    
    for direction_method in ['uniform', 'monotonic_growth']:
        print(f"\n{'='*70}")
        print(f"RUNNING: {direction_method.upper()} DIRECTION")
        print('='*70)
        
        # Configure
        config = AnalysisConfig(
            dataset_name=dataset,
            target_displacements=[target],
            stage_increment=0.5,
            iterations_per_stage=10,
            k_neighbors=10,
            direction_method=direction_method,
            enable_coverage_objective=True,
            run_benchmark_first=True,
            error_budget_factor=0.35,
            min_coverage_factor=0.25,
            coverage_displacement_weight=2.0,
            coverage_error_weight=1.0,
            use_staged_budget=True,
            save_all_stages=False,
            output_dir=f'results_comparison_{direction_method}'
        )
        
        # Run analysis
        analyzer = TDAPrivacyAnalyzer(config)
        analyzer.load_data(f'data/{dataset}.csv')
        analyzer.run_complete_analysis()
        
        # Get displacement statistics for each error type
        original_data = analyzer.original_data
        stats_by_type = {}
        
        for error_type in ['topological', 'statistical', 'density']:
            # Load final perturbed data
            final_data = pd.read_csv(
                f'{config.output_dir}/displacement_{target}%/{dataset}_{target}%_{error_type}.csv'
            )[['x', 'y']].values
            
            # Calculate displacements
            displacements = np.linalg.norm(final_data - original_data, axis=1)
            x_range = original_data[:, 0].max() - original_data[:, 0].min()
            y_range = original_data[:, 1].max() - original_data[:, 1].min()
            scale = min(x_range, y_range)
            displacement_pcts = (displacements / scale) * 100
            
            stats_by_type[error_type] = {
                'mean': displacement_pcts.mean(),
                'median': np.median(displacement_pcts),
                'min': displacement_pcts.min(),
                'max': displacement_pcts.max(),
                'std': displacement_pcts.std(),
                'pct_below_half_target': (displacement_pcts < target/2).sum() / len(displacement_pcts) * 100
            }
        
        results[direction_method] = stats_by_type
    
    # Print comparison
    print(f"\n{'='*70}")
    print("COMPARISON RESULTS")
    print('='*70)
    
    for error_type in ['topological', 'statistical', 'density']:
        print(f"\n{error_type.upper()}:")
        print(f"{'Metric':<25} {'uniform':>15} {'monotonic_growth':>15} {'Improvement':>15}")
        print('-' * 70)
        
        uniform_stats = results['uniform'][error_type]
        monotonic_stats = results['monotonic_growth'][error_type]
        
        for metric in ['min', 'mean', 'median', 'max', 'std', 'pct_below_half_target']:
            uniform_val = uniform_stats[metric]
            monotonic_val = monotonic_stats[metric]
            
            if metric == 'pct_below_half_target':
                # Lower is better for this metric
                improvement = ((uniform_val - monotonic_val) / uniform_val * 100) if uniform_val > 0 else 0
                improvement_str = f"{improvement:+.1f}%"
            else:
                # Higher is better for displacement metrics
                improvement = ((monotonic_val - uniform_val) / uniform_val * 100) if uniform_val > 0 else 0
                improvement_str = f"{improvement:+.1f}%"
            
            print(f"{metric:<25} {uniform_val:>14.2f}% {monotonic_val:>14.2f}% {improvement_str:>15}")
    
    print("\n" + '='*70)
    print("KEY FINDINGS:")
    print('='*70)
    
    # Find most dramatic improvement
    for error_type in ['topological', 'statistical', 'density']:
        uniform_min = results['uniform'][error_type]['min']
        monotonic_min = results['monotonic_growth'][error_type]['min']
        improvement = ((monotonic_min - uniform_min) / uniform_min * 100) if uniform_min > 0 else float('inf')
        
        print(f"\n{error_type.upper()}:")
        print(f"  Minimum displacement improved from {uniform_min:.2f}% → {monotonic_min:.2f}%")
        print(f"  That's a {improvement:.0f}% increase!")
        print(f"  Points below {target/2}% threshold: {results['uniform'][error_type]['pct_below_half_target']:.1f}% → "
              f"{results['monotonic_growth'][error_type]['pct_below_half_target']:.1f}%")

if __name__ == '__main__':
    run_comparison(dataset='circle', target=5.0)
