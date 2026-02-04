"""
Test the new simplified workflow on dino dataset.
"""

from generate_frames_new import SimplifiedFrameGenerator

print("Testing new simplified workflow on dino dataset...")

generator = SimplifiedFrameGenerator(
    dataset_name="dino",
    final_fraction=0.5,
    random_seed=42
)

results = generator.generate_all()

print("\n✓ TEST COMPLETE!")
print("\nCheck Result/dino/ for:")
print("  - frame_*.csv files (FPS gradual removal)")
print("  - final_fps_only.csv")
print("  - final_stat_opt.csv")
print("  - final_topo_opt.csv")
print("  - final_density_opt.csv")
