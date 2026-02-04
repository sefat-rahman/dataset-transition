"""
Batch runner for all point manipulation methods.

Executes all combinations of:
- Removal: FPS, Anti-FPS, Random (at 25%, 50%)
- Addition: kNN, Duplicate (at 125%, 150%)

For all datasets.
"""

import sys
from pathlib import Path
from removal_methods import FPSRemover, AntiFPSRemover, RandomRemover
from addition_methods import kNNAdder, DuplicationAdder

# All datasets
DATASETS = [
    "dino", "star", "bullseye", "circle", "dots", "down_parab",
    "h_lines", "high_lines", "rando", "random", "slant_down", "slant_up",
    "slant", "big_slant", "v_lines", "wide_lines", "x"
]


def run_removal_methods(dataset_name: str, skip_existing: bool = True):
    """Run all removal methods for a dataset."""
    
    print("\n" + "="*70)
    print(f"  REMOVAL METHODS: {dataset_name.upper()}")
    print("="*70)
    
    # Methods and their target fractions
    methods = [
        (FPSRemover, 0.50, "50%"),
        (FPSRemover, 0.25, "25%"),
        (AntiFPSRemover, 0.50, "50%"),
        (AntiFPSRemover, 0.25, "25%"),
        (RandomRemover, 0.50, "50%"),
        (RandomRemover, 0.25, "25%"),
    ]
    
    results = {}
    
    for method_class, target_fraction, pct_label in methods:
        method_name = method_class.__name__.replace("Remover", "")
        key = f"{method_name}_{pct_label}"
        
        # Check if already exists
        output_dir = Path("Result_New") / "Removal" / pct_label / method_name.upper() / dataset_name
        if skip_existing and output_dir.exists():
            frame_files = list(output_dir.glob("frame_*.csv"))
            opt_files = list(output_dir.glob("final_*_opt.csv"))
            if len(frame_files) > 0 and len(opt_files) == 3:
                print(f"\n[SKIP] {key} - Already exists")
                results[key] = {'status': 'skipped', 'output_dir': str(output_dir)}
                continue
        
        print(f"\n{'='*70}")
        print(f"  Running: {key}")
        print(f"{'='*70}")
        
        try:
            remover = method_class(
                dataset_name=dataset_name,
                target_fraction=target_fraction,
                random_seed=42
            )
            
            result = remover.run_complete_pipeline(
                perturbation_strength=0.5,
                max_iterations=300
            )
            
            results[key] = {'status': 'success', **result}
            print(f"\n[OK] {key} completed successfully")
            
        except Exception as e:
            print(f"\n[FAIL] {key} failed: {e}")
            results[key] = {'status': 'failed', 'error': str(e)}
    
    return results


def run_addition_methods(dataset_name: str, skip_existing: bool = True):
    """Run all addition methods for a dataset."""
    
    print("\n" + "="*70)
    print(f"  ADDITION METHODS: {dataset_name.upper()}")
    print("="*70)
    
    # Methods and their target fractions
    methods = [
        (kNNAdder, 1.25, "125%", {'k': 5}),
        (kNNAdder, 1.50, "150%", {'k': 5}),
        (DuplicationAdder, 1.25, "125%", {}),
        (DuplicationAdder, 1.50, "150%", {}),
    ]
    
    results = {}
    
    for method_class, target_fraction, pct_label, kwargs in methods:
        method_name = method_class.__name__.replace("Adder", "")
        key = f"{method_name}_{pct_label}"
        
        # Check if already exists
        output_dir = Path("Result_New") / "Addition" / pct_label / method_name / dataset_name
        if skip_existing and output_dir.exists():
            frame_files = list(output_dir.glob("frame_*.csv"))
            opt_files = list(output_dir.glob("final_*_opt.csv"))
            if len(frame_files) > 0 and len(opt_files) == 3:
                print(f"\n[SKIP] {key} - Already exists")
                results[key] = {'status': 'skipped', 'output_dir': str(output_dir)}
                continue
        
        print(f"\n{'='*70}")
        print(f"  Running: {key}")
        print(f"{'='*70}")
        
        try:
            adder = method_class(
                dataset_name=dataset_name,
                target_fraction=target_fraction,
                random_seed=42,
                **kwargs
            )
            
            result = adder.run_complete_pipeline(
                perturbation_strength=0.5,
                max_iterations=300
            )
            
            results[key] = {'status': 'success', **result}
            print(f"\n[OK] {key} completed successfully")
            
        except Exception as e:
            print(f"\n[FAIL] {key} failed: {e}")
            results[key] = {'status': 'failed', 'error': str(e)}
    
    return results


def run_all_datasets(datasets=None, skip_existing=True):
    """Run all methods on all datasets."""
    
    if datasets is None:
        datasets = DATASETS
    
    print("="*70)
    print("  BATCH RUNNER: ALL METHODS ON ALL DATASETS")
    print("="*70)
    print(f"\nDatasets: {len(datasets)}")
    print(f"Skip existing: {skip_existing}")
    print(f"\nMethods:")
    print("  Removal: FPS, Anti-FPS, Random (25%, 50%)")
    print("  Addition: kNN, Duplicate (125%, 150%)")
    print()
    
    all_results = {}
    
    for i, dataset in enumerate(datasets, 1):
        print("\n" + "="*70)
        print(f"  DATASET {i}/{len(datasets)}: {dataset.upper()}")
        print("="*70)
        
        dataset_results = {}
        
        try:
            # Run removal methods
            removal_results = run_removal_methods(dataset, skip_existing=skip_existing)
            dataset_results['removal'] = removal_results
            
            # Run addition methods
            addition_results = run_addition_methods(dataset, skip_existing=skip_existing)
            dataset_results['addition'] = addition_results
            
            all_results[dataset] = dataset_results
            
        except Exception as e:
            print(f"\n[FAIL] Dataset {dataset} failed: {e}")
            all_results[dataset] = {'status': 'failed', 'error': str(e)}
    
    # Print summary
    print("\n\n" + "="*70)
    print("  BATCH PROCESSING COMPLETE")
    print("="*70)
    
    total_success = 0
    total_failed = 0
    total_skipped = 0
    
    for dataset, results in all_results.items():
        if 'status' in results and results['status'] == 'failed':
            total_failed += 1
        else:
            for category in ['removal', 'addition']:
                if category in results:
                    for method, result in results[category].items():
                        if result['status'] == 'success':
                            total_success += 1
                        elif result['status'] == 'failed':
                            total_failed += 1
                        elif result['status'] == 'skipped':
                            total_skipped += 1
    
    print(f"\nTotal successful: {total_success}")
    print(f"Total failed: {total_failed}")
    print(f"Total skipped: {total_skipped}")
    print(f"\nResults saved in: Result_New/")
    print("="*70)


def main():
    """Main entry point."""
    
    # Check if specific dataset provided
    if len(sys.argv) > 1:
        dataset = sys.argv[1]
        if dataset not in DATASETS:
            print(f"Error: Unknown dataset '{dataset}'")
            print(f"Available: {', '.join(DATASETS)}")
            sys.exit(1)
        
        print(f"Running all methods for: {dataset}")
        run_removal_methods(dataset, skip_existing=False)
        run_addition_methods(dataset, skip_existing=False)
    else:
        # Run all datasets
        run_all_datasets(skip_existing=True)


if __name__ == "__main__":
    main()
