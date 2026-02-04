"""Quick test to verify ideal target distance calculation."""

n_frames = 5
total_distance = 201.6835

print("Frame | Alpha | Ideal Target Distance")
print("-" * 45)
for t in range(n_frames + 1):
    alpha = t / n_frames
    ideal_target_distance = alpha * total_distance
    print(f"  {t}   | {alpha:.2f}  | {ideal_target_distance:.4f}")

print(f"\nAverage of intermediate frames (1 to {n_frames-1}):")
intermediate_targets = [(t / n_frames) * total_distance for t in range(1, n_frames)]
avg_target = sum(intermediate_targets) / len(intermediate_targets)
print(f"  {avg_target:.4f}")
