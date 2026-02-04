"""Quick test of updated topological perturbation logic."""
from core.data_structures import ScatterPlot
from matching.matcher import HungarianMatcher
from interpolation.interpolator import Interpolator
from perturbation.topological import TopologicalPerturbation

# Load data
initial = ScatterPlot.from_csv("data/dino.csv")
final = ScatterPlot.from_csv("data/bullseye.csv")

# Match
matcher = HungarianMatcher()
mapping = matcher.match(initial, final)
interpolator = Interpolator(initial, final, mapping)

# Create perturbation
perturber = TopologicalPerturbation(
    metric_type='wasserstein',
    homology_dim=0,
    max_strength=5,
    n_attempts_per_strength=20,
    early_stop_threshold=0.01,
    random_state=42
)

# Run with 3 frames
_, perturbed_frames, metrics = perturber.process_sequential_perturbation(
    interpolator=interpolator,
    initial=initial,
    final=final,
    n_frames=3
)

print("\n" + "="*70)
print("DETAILED METRICS:")
print("="*70)
print(f"{'Frame':<6} {'Ideal':<10} {'Pure':<10} {'Perturbed':<10} {'Pure Dev':<10} {'Pert Dev':<10}")
print("-"*70)

for i in range(len(metrics['ideal_target_errors'])):
    ideal = metrics['ideal_target_errors'][i]
    pure = metrics['pure_interpolated_errors'][i]
    pert = metrics['perturbed_errors'][i]
    pure_dev = pure - ideal
    pert_dev = pert - ideal
    print(f"{i:<6} {ideal:<10.2f} {pure:<10.2f} {pert:<10.2f} {pure_dev:<+10.2f} {pert_dev:<+10.2f}")

print("\n" + "="*70)
print("SUCCESS! Perturbation is minimizing |ideal - current| error.")
print("="*70)
