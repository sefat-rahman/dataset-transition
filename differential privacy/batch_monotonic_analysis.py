"""
Batch analysis using monotonic_growth direction method for all datasets.
Generates results to compare with previous uniform direction approach.
"""
import os
import numpy as np
import pandas as pd
from tqdm import tqdm
from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer

# All datasets to process
DATASETS = [
    'big_slant',
    'bullseye',
    'circle',
    'dino',
    'dots',
    'down_parab',
    'high_lines',
    'h_lines',
    'rando',
    'random',
    'slant',
    'slant_down',
    'slant_up',
    'star',
    'v_lines',
    'wide_lines',
    'x'
]

def run_dataset_analysis(dataset_name, target=5.0, output_base='results_monotonic_all'):
    """
    Run analysis for a single dataset.
    
    Args:
        dataset_name: Name of dataset (without .csv extension)
        target: Target displacement percentage
        output_base: Base directory for results
    """
    print(f"\n{'='*70}")
    print(f"DATASET: {dataset_name.upper()}")
    print('='*70)
    
    # Configure
    config = AnalysisConfig(
        target_displacements=[target],
        stage_increment=0.5,
        iterations_per_stage=10,
        k_neighbors=10,
        direction_method='monotonic_growth',
        enable_coverage_objective=True,
        run_benchmark_first=True,
        error_budget_factor=0.35,
        min_coverage_factor=0.25,
        displacement_weight=2.0,
        error_weight=1.0,
        use_staged_budget=True,
        save_all_stages=False,
        output_dir=f'{output_base}/{dataset_name}'
    )
    
    # Run analysis
    analyzer = TDAPrivacyAnalyzer(config)
    analyzer.load_and_initialize(f'data/{dataset_name}.csv')
    analyzer.run_complete_analysis()
    
    # Extract displacement statistics
    original_data = analyzer.original_data
    stats = {}
    
    for error_type in ['topological', 'statistical', 'density']:
        # Load final perturbed data
        csv_path = f'{config.output_dir}/displacement_{target}%/{dataset_name}_{target}%_{error_type}.csv'
        
        if not os.path.exists(csv_path):
            print(f"  Warning: {csv_path} not found, skipping {error_type}")
            continue
            
        final_data = pd.read_csv(csv_path)[['x', 'y']].values
        
        # Calculate displacements
        displacements = np.linalg.norm(final_data - original_data, axis=1)
        x_range = original_data[:, 0].max() - original_data[:, 0].min()
        y_range = original_data[:, 1].max() - original_data[:, 1].min()
        scale = min(x_range, y_range)
        displacement_pcts = (displacements / scale) * 100
        
        # Calculate minimum threshold (25% of target)
        min_threshold = target * 0.25
        coverage = (displacement_pcts >= min_threshold).sum() / len(displacement_pcts) * 100
        
        stats[error_type] = {
            'mean': displacement_pcts.mean(),
            'median': np.median(displacement_pcts),
            'min': displacement_pcts.min(),
            'max': displacement_pcts.max(),
            'std': displacement_pcts.std(),
            'coverage': coverage,
            'n_points': len(displacement_pcts)
        }
    
    return stats


def main():
    """Run batch analysis for all datasets."""
    print("\n" + "="*70)
    print("BATCH MONOTONIC GROWTH ANALYSIS - ALL DATASETS")
    print("="*70)
    print(f"Total datasets: {len(DATASETS)}")
    print(f"Target displacement: 5.0%")
    print(f"Direction method: monotonic_growth")
    print(f"Coverage objective: ENABLED")
    print("="*70)
    
    # Storage for all results
    all_results = {}
    
    # Process each dataset
    for dataset in tqdm(DATASETS, desc="Processing datasets"):
        try:
            stats = run_dataset_analysis(dataset, target=5.0)
            all_results[dataset] = stats
        except Exception as e:
            print(f"\n  ERROR processing {dataset}: {e}")
            all_results[dataset] = {'error': str(e)}
    
    # Generate summary report
    print("\n\n" + "="*70)
    print("SUMMARY REPORT - ALL DATASETS")
    print("="*70)
    
    summary_data = []
    
    for dataset in DATASETS:
        if dataset not in all_results or 'error' in all_results[dataset]:
            continue
            
        stats = all_results[dataset]
        
        for error_type in ['topological', 'statistical', 'density']:
            if error_type not in stats:
                continue
                
            s = stats[error_type]
            summary_data.append({
                'dataset': dataset,
                'error_type': error_type,
                'n_points': s['n_points'],
                'min_disp_%': s['min'],
                'mean_disp_%': s['mean'],
                'median_disp_%': s['median'],
                'max_disp_%': s['max'],
                'std_%': s['std'],
                'coverage_%': s['coverage']
            })
    
    # Create DataFrame
    summary_df = pd.DataFrame(summary_data)
    
    # Save to CSV
    summary_csv = 'results_monotonic_all/SUMMARY_ALL_DATASETS.csv'
    os.makedirs('results_monotonic_all', exist_ok=True)
    summary_df.to_csv(summary_csv, index=False)
    print(f"\n[SAVED] Summary saved to: {summary_csv}")
    
    # Print key statistics
    print("\n--- KEY STATISTICS ACROSS ALL DATASETS ---")
    print(f"\nTotal datasets processed: {len(summary_df['dataset'].unique())}")
    print(f"Total analyses: {len(summary_df)}")
    
    print("\n--- MINIMUM DISPLACEMENT (worst case per dataset) ---")
    min_stats = summary_df.groupby('dataset')['min_disp_%'].min().sort_values()
    print(min_stats.to_string())
    
    print("\n--- COVERAGE (% points >= 1.25%) ---")
    coverage_stats = summary_df.groupby('dataset')['coverage_%'].mean().sort_values(ascending=False)
    print(coverage_stats.to_string())
    
    print("\n--- DATASETS WITH 100% COVERAGE ---")
    perfect_coverage = summary_df[summary_df['coverage_%'] == 100.0]['dataset'].unique()
    print(f"Count: {len(perfect_coverage)}/{len(DATASETS)}")
    print(list(perfect_coverage))
    
    print("\n--- DATASETS WITH <100% COVERAGE ---")
    imperfect_coverage = summary_df[summary_df['coverage_%'] < 100.0]
    if len(imperfect_coverage) > 0:
        print(imperfect_coverage[['dataset', 'error_type', 'coverage_%', 'min_disp_%']].to_string(index=False))
    else:
        print("None! All datasets achieved 100% coverage!")
    
    print("\n" + "="*70)
    print("BATCH ANALYSIS COMPLETE")
    print("="*70)
    print(f"Results saved to: results_monotonic_all/")
    print(f"Summary report: {summary_csv}")
    print("="*70)


if __name__ == '__main__':
    main()
