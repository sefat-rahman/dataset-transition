"""
Test complete workflow:
1. Generate FPS frames (CSV + PNG) using existing algorithm
2. Optimize final frame (3 ways)
"""

from generate_frames import FrameGenerator
from reduction_strategy import ReductionStrategy
from optimize_final_frames import optimize_final_frames

print("="*70)
print("  TESTING COMPLETE WORKFLOW ON DINO")
print("="*70)

# Step 1: Generate FPS frames using existing proven algorithm
print("\n[STEP 1] Generating FPS frames (CSV + PNG)...")
generator = FrameGenerator(
    dataset_name="dino",
    strategy=ReductionStrategy.FPS_ONLY,
    final_fraction=0.5,
    random_seed=42
)

generator.generate_all_frames()

# Step 2: Optimize final frame
print("\n\n[STEP 2] Optimizing final frame (3 ways)...")

# Calculate number of frames
import pandas as pd
df = pd.read_csv("data/dino.csv")
n_original = len(df)
n_final = int(n_original * 0.5)
n_frames = n_original - n_final + 1

results = optimize_final_frames("dino", n_frames)

print("\n\n" + "="*70)
print("  COMPLETE WORKFLOW TEST FINISHED!")
print("="*70)
print("\nCheck Result/FPS_ONLY/dino/ for:")
print("  - frame_*.csv and frame_*.png (FPS gradual removal)")
print("  - final_fps_only.csv/.png")
print("  - final_stat_opt.csv/.png")
print("  - final_topo_opt.csv/.png")
print("  - final_density_opt.csv/.png")
