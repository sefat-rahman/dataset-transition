"""
Generate topological perturbation for Wasserstein metrics only (skip slow bottleneck).
"""
import argparse
import sys
from pathlib import Path

from core.data_structures import ScatterPlot
from matching.matcher import HungarianMatcher
from interpolation.interpolator import Interpolator
from perturbation.topological import TopologicalPerturbation
from perturbation.recorder import PerturbationRecorder


def main():
    """Main pipeline - Wasserstein metrics only."""
    initial_name = "dino"
    final_name = "bullseye"
    n_frames = 20
    base_output_dir = f"Results/{initial_name}_to_{final_name}/topological"
    
    print("=" * 70)
    print(f"Topological Perturbation (Wasserstein Only): {initial_name} → {final_name}")
    print("=" * 70)
    
    # Load data
    print("\n1. Loading scatter plots...")
    initial = ScatterPlot.from_csv(f"data/{initial_name}.csv")
    final = ScatterPlot.from_csv(f"data/{final_name}.csv")
    print(f"   Initial: {initial}")
    print(f"   Final: {final}")
    
    # Create interpolator
    print("\n2. Creating interpolator...")
    matcher = HungarianMatcher()
    mapping = matcher.match(initial, final)
    interpolator = Interpolator(initial, final, mapping)
    print(f"   Matched {len(mapping.one_to_one)} point pairs")
    
    # Process only Wasserstein metrics
    topo_metrics = [
        ('wasserstein', 0, 'H0_wasserstein'),
        ('wasserstein', 1, 'H1_wasserstein'),
    ]
    
    print("\n3. Processing Wasserstein metrics...")
    
    # Generate baseline
    baseline_frames = list(interpolator.generate_frames(n_frames))
    
    all_results = {}
    
    for metric_type, homology_dim, metric_name in topo_metrics:
        print(f"\n   Processing: {metric_name}")
        
        perturber = TopologicalPerturbation(
            metric_type=metric_type,
            homology_dim=homology_dim,
            max_strength=10,
            n_attempts_per_strength=50,
            early_stop_threshold=0.01,
            random_state=42
        )
        
        _, perturbed_frames, metrics = perturber.process_sequential_perturbation(
            interpolator=interpolator,
            initial=initial,
            final=final,
            n_frames=n_frames
        )
        
        all_results[metric_name] = {
            'frames': perturbed_frames,
            'metrics': metrics
        }
    
    # Save results
    print("\n4. Saving results...")
    
    import csv
    import os
    import matplotlib.pyplot as plt
    
    for metric_name, result in all_results.items():
        metric_dir = f"{base_output_dir}/{metric_name}"
        print(f"\n   Saving {metric_name} to {metric_dir}/")
        
        recorder = PerturbationRecorder(metric_dir)
        
        # Save frames
        recorder.save_frame_visualizations(baseline_frames, result['frames'])
        recorder.save_frames_csv(baseline_frames, result['frames'])
        
        # Save metrics CSV
        metrics_dict = {
            'pure_interpolated': result['metrics']['pure_interpolated_errors'],
            'perturbed': result['metrics']['perturbed_errors'],
            'ideal_target': result['metrics']['ideal_target_errors'],
            'strength_used': result['metrics']['strength_used']
        }
        
        metrics_file = os.path.join(metric_dir, 'metrics', 'topo_error.csv')
        os.makedirs(os.path.dirname(metrics_file), exist_ok=True)
        
        with open(metrics_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['frame', 'ideal_target_distance', 'pure_interpolation_error', 
                           'perturbation_error', 'strength_used', 'deviation_from_ideal'])
            
            for i in range(len(metrics_dict['pure_interpolated'])):
                ideal_target = metrics_dict['ideal_target'][i]
                pure_err = metrics_dict['pure_interpolated'][i]
                perturb_err = metrics_dict['perturbed'][i]
                strength = metrics_dict['strength_used'][i]
                deviation = perturb_err - ideal_target
                
                writer.writerow([i, ideal_target, pure_err, perturb_err, strength, deviation])
        
        print(f"      ✓ Saved metrics to {metrics_file}")
        
        # Plot distance progression
        plot_file = os.path.join(metric_dir, 'plots', 'distance_progression.png')
        os.makedirs(os.path.dirname(plot_file), exist_ok=True)
        
        frames = list(range(len(metrics_dict['pure_interpolated'])))
        
        plt.figure(figsize=(10, 6))
        plt.plot(frames, metrics_dict['ideal_target'], 'k--', linewidth=2, label='Ideal Target', alpha=0.7)
        plt.plot(frames, metrics_dict['pure_interpolated'], 'b-', linewidth=2, label='Pure Interpolation', alpha=0.7)
        plt.plot(frames, metrics_dict['perturbed'], 'r-', linewidth=2, label='Perturbed', alpha=0.7)
        
        plt.xlabel('Frame', fontsize=12)
        plt.ylabel(f'Distance from Initial ({metric_name})', fontsize=12)
        plt.title(f'Distance Progression: {initial_name} → {final_name}\n{metric_name}', fontsize=14)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(plot_file, dpi=150)
        plt.close()
        
        print(f"      ✓ Saved plot to {plot_file}")
    
    print("\n" + "=" * 70)
    print("✓ Complete!")
    print("=" * 70)
    print(f"\nOutput: {base_output_dir}/H0_wasserstein/ and H1_wasserstein/")
    print(f"  • CSV metrics with ideal target distances")
    print(f"  • Distance progression plots")


if __name__ == "__main__":
    main()
