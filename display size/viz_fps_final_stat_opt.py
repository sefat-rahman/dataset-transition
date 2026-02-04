import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import gridspec

# try to import ripser/persim
try:
    from ripser import ripser
    from persim import plot_diagrams
except Exception:
    ripser = None
    plot_diagrams = None

DATASETS = ["dino", "bullseye", "circle", "dots", "star"]
BASE_DIR = Path("Result_New")
DATA_DIR = Path("data")
OUT_DIR = Path("visualizations")
OUT_DIR.mkdir(exist_ok=True)

# compute base width/height from 6" diagonal at 16:9
diag_100 = 6.0
aspect_w = 16.0
aspect_h = 9.0
w100 = diag_100 * ( (aspect_w**2 / (aspect_w**2 + aspect_h**2)) ** 0.5 )
h100 = w100 * (aspect_h / aspect_w)
# scaling factors for percentages
percent_list = [25, 50, 100, 125, 150]
scale_map = {
    25: 0.50,
    50: 0.75,
    100: 1.0,
    125: 1.5,
    150: 2.0
}

# helper to load final_stat_opt or fallback
def find_final_stat_file(dataset: str, op_type: str, pct_label: str, method: str):
    """Look for final_stat_opt.csv under Result_New/{op_type}/{pct_label}/{method}/{dataset}/"""
    p = BASE_DIR / op_type / pct_label / method / dataset / "final_stat_opt.csv"
    if p.exists():
        return p
    # try lowercase or alternative names
    p2 = BASE_DIR / op_type / pct_label / method / dataset / "final_stat_opt.csv"
    if p2.exists():
        return p2
    return None

for ds in DATASETS:
    print(f"Processing dataset: {ds}")
    files = {}
    # removal 25% & 50% FPS
    for pct in (25, 50):
        pct_label = f"{pct}%"
        f = find_final_stat_file(ds, "Removal", pct_label, "FPS")
        if f is None:
            print(f"  Warning: missing Removal FPS {pct}% for {ds}")
        files[pct] = f
    # 100%: original data
    orig = DATA_DIR / f"{ds}.csv"
    if not orig.exists():
        print(f"  Error: original data file missing: {orig}")
    files[100] = orig
    # additions 125% & 150%: prefer kNN, fallback to DUPLICATE
    for pct in (125, 150):
        pct_label = f"{pct}%"
        f = find_final_stat_file(ds, "Addition", pct_label, "kNN")
        if f is None:
            f = find_final_stat_file(ds, "Addition", pct_label, "DUPLICATE")
        if f is None:
            print(f"  Warning: missing Addition {pct}% for {ds}")
        files[pct] = f

    # load point sets
    point_sets = {}
    counts = {}
    for pct in percent_list:
        f = files.get(pct)
        if f is None:
            point_sets[pct] = None
            counts[pct] = 0
            continue
        try:
            df = pd.read_csv(f)
            # Expect columns x,y
            if 'x' in df.columns and 'y' in df.columns:
                pts = df[['x','y']].to_numpy()
            else:
                # fallback: first two columns
                pts = df.iloc[:,0:2].to_numpy()
            point_sets[pct] = pts
            counts[pct] = pts.shape[0]
        except Exception as e:
            print(f"  Failed to load {f}: {e}")
            point_sets[pct] = None
            counts[pct] = 0

    # create scatter figure in one row
    # To ensure correct physical sizes, we create individual subplots with fixed aspect
    # and arrange them with proper width ratios
    
    widths_inches = [scale_map[p]*w100 for p in percent_list]
    heights_inches = [scale_map[p]*h100 for p in percent_list]
    
    # Total figure size
    spacing = 0.5  # inches between subplots
    total_w = sum(widths_inches) + spacing * (len(percent_list) - 1)
    max_h = max(heights_inches) + 1.0  # extra for title
    
    fig = plt.figure(figsize=(total_w, max_h))
    
    # Manually position each subplot to get exact physical sizes
    current_x = 0
    for i, pct in enumerate(percent_list):
        # Calculate subplot position in figure coordinates (0-1)
        left = current_x / total_w
        width = widths_inches[i] / total_w
        bottom = 0.5 - (heights_inches[i] / max_h) / 2  # center vertically
        height = heights_inches[i] / max_h
        
        ax = fig.add_axes([left, bottom, width, height])
        pts = point_sets[pct]
        
        if pts is None or pts.size == 0:
            ax.text(0.5, 0.5, 'missing', ha='center', va='center', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% (0)", fontsize=10, pad=5)
        else:
            # Plot points
            ax.scatter(pts[:,0], pts[:,1], s=10, c='k', alpha=0.7)
            
            # Set data limits with padding
            xmin, xmax = pts[:,0].min(), pts[:,0].max()
            ymin, ymax = pts[:,1].min(), pts[:,1].max()
            dx = (xmax - xmin) * 0.05 if xmax > xmin else 1.0
            dy = (ymax - ymin) * 0.05 if ymax > ymin else 1.0
            ax.set_xlim(xmin-dx, xmax+dx)
            ax.set_ylim(ymin-dy, ymax+dy)
            
            # Equal aspect ratio for the data
            ax.set_aspect('equal')
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% ({counts[pct]})", fontsize=10, pad=5)
        
        # Move to next subplot position
        current_x += widths_inches[i] + spacing
    
    out_img = OUT_DIR / f"{ds}_fps_points_row.png"
    fig.suptitle(f"{ds} — FPS / final_stat_opt — point clouds (scaled display sizes)", 
                 fontsize=12, y=0.95)
    fig.savefig(out_img, dpi=300)
    plt.close(fig)
    print(f"  Saved point row: {out_img}")

    # persistence diagrams side-by-side
    if ripser is None or plot_diagrams is None:
        print("  ripser/persim not available — skipping persistence diagrams")
        continue

    # For persistence diagrams we use the same display size (100%) for each subplot
    widths_persistence = [w100 for _ in percent_list]
    heights_persistence = [h100 for _ in percent_list]
    total_w2 = sum(widths_persistence)
    max_h2 = max(heights_persistence)

    fig2 = plt.figure(figsize=(total_w2, max_h2))
    gs2 = gridspec.GridSpec(1, len(percent_list), width_ratios=widths_persistence, figure=fig2)

    for i, pct in enumerate(percent_list):
        ax = fig2.add_subplot(gs2[0, i])
        pts = point_sets[pct]
        if pts is None or pts.size == 0:
            ax.text(0.5, 0.5, 'missing', ha='center', va='center')
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% (0)")
            continue
        try:
            dgms = ripser(pts)['dgms']
            plot_diagrams(dgms, show=False, ax=ax)
            ax.set_title(f"{pct}% ({counts[pct]})")
        except Exception as e:
            ax.text(0.5, 0.5, f'err: {e}', ha='center', va='center')
            ax.set_xticks([])
            ax.set_yticks([])

    out_img2 = OUT_DIR / f"{ds}_fps_persistence_row.png"
    fig2.suptitle(f"{ds} — FPS / final_stat_opt — persistence diagrams")
    fig2.savefig(out_img2, dpi=300, bbox_inches='tight')
    plt.close(fig2)
    print(f"  Saved persistence row: {out_img2}")

print("All datasets processed. Visualizations saved in:", OUT_DIR)
