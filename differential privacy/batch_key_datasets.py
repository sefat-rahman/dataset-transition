"""
Batch analysis for key datasets using monotonic_growth direction.
Simplified version focusing on representative datasets.
"""
import os
import sys
import numpy as np
import pandas as pd
from tda_privacy.core import AnalysisConfig
from tda_privacy_analyzer import TDAPrivacyAnalyzer

# Key datasets to demonstrate
DATASETS = [
    'circle',
    'dino',
    'star',
    'bullseye',
    'x'
]

def run_dataset_analysis(dataset_name, target=5.0, output_base='results_monotonic_key'):
    """Run analysis for a single dataset."""
    print(f"\n{'='*70}")
    print(f"PROCESSING: {dataset_name.upper()}")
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
        save_visualizations=False,  # Disable to speed up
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
            print(f"  Warning: {csv_path} not found")
            continue
            
        final_data = pd.read_csv(csv_path)[['x', 'y']].values
        
        # Calculate displacements
        displacements = np.linalg.norm(final_data - original_data, axis=1)
        x_range = original_data[:, 0].max() - original_data[:, 0].min()
        y_range = original_data[:, 1].max() - original_data[:, 1].min()
        scale = min(x_range, y_range)
        displacement_pcts = (displacements / scale) * 100
        
        # Calculate coverage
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
        
        # Print quick summary
        print(f"  {error_type.upper()}: min={stats[error_type]['min']:.2f}%, "
              f"mean={stats[error_type]['mean']:.2f}%, "
              f"coverage={stats[error_type]['coverage']:.1f}%")
    
    return stats


def main():
    """Run batch analysis for key datasets."""
    print("\n" + "="*70)
    print("MONOTONIC GROWTH ANALYSIS - KEY DATASETS")
    print("="*70)
    print(f"Datasets: {', '.join(DATASETS)}")
    print(f"Target displacement: 5.0%")
    print(f"Direction method: monotonic_growth")
    print("="*70)
    
    # Storage for results
    all_results = {}
    
    # Process each dataset
    for i, dataset in enumerate(DATASETS, 1):
        print(f"\n[{i}/{len(DATASETS)}] Processing {dataset}...")
        try:
            stats = run_dataset_analysis(dataset, target=5.0)
            all_results[dataset] = stats
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback
            traceback.print_exc()
            all_results[dataset] = {'error': str(e)}
    
    # Generate summary
    print("\n\n" + "="*70)
    print("SUMMARY - MONOTONIC GROWTH RESULTS")
    print("="*70)
    
    summary_rows = []
    
    for dataset in DATASETS:
        if dataset not in all_results or 'error' in all_results[dataset]:
            print(f"\n{dataset}: FAILED")
            continue
            
        print(f"\n{dataset.upper()}:")
        stats = all_results[dataset]
        
        for error_type in ['topological', 'statistical', 'density']:
            if error_type not in stats:
                continue
                
            s = stats[error_type]
            print(f"  {error_type:12s}: min={s['min']:5.2f}%, mean={s['mean']:5.2f}%, "
                  f"coverage={s['coverage']:5.1f}% ({s['n_points']} pts)")
            
            summary_rows.append({
                'dataset': dataset,
                'error_type': error_type,
                'n_points': s['n_points'],
                'min_%': round(s['min'], 2),
                'mean_%': round(s['mean'], 2),
                'median_%': round(s['median'], 2),
                'max_%': round(s['max'], 2),
                'std_%': round(s['std'], 2),
                'coverage_%': round(s['coverage'], 1)
            })
    
    # Save summary
    if summary_rows:
        summary_df = pd.DataFrame(summary_rows)
        summary_csv = 'results_monotonic_key/SUMMARY.csv'
        os.makedirs('results_monotonic_key', exist_ok=True)
        summary_df.to_csv(summary_csv, index=False)
        
        print(f"\n{'='*70}")
        print(f"[SAVED] Summary: {summary_csv}")
        
        # Print key statistics
        print(f"\n--- KEY FINDINGS ---")
        print(f"Minimum displacement range: {summary_df['min_%'].min():.2f}% - {summary_df['min_%'].max():.2f}%")
        print(f"Mean displacement range: {summary_df['mean_%'].min():.2f}% - {summary_df['mean_%'].max():.2f}%")
        print(f"Coverage range: {summary_df['coverage_%'].min():.1f}% - {summary_df['coverage_%'].max():.1f}%")
        print(f"Datasets with 100% coverage: {len(summary_df[summary_df['coverage_%'] == 100.0]['dataset'].unique())}/{len(DATASETS)}")
        
        print(f"\n{'='*70}")
        print("COMPLETE!")
        print("="*70)


if __name__ == '__main__':
    main()
