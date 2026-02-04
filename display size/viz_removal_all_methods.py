"""
Visualize removal results for all methods and optimization types.

For each dataset, creates visualizations showing:
- 25%, 50%, 100% (original) point clouds with scaled display sizes
- Corresponding persistence diagrams at uniform size

Covers all combinations of:
- Methods: FPS, ANTI_FPS, RANDOM
- Optimizations: topo, stat, density
"""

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
OUT_DIR = Path("visualizations_removal")
OUT_DIR.mkdir(exist_ok=True)

# Display size calculations
# 100% = 6" diagonal at 16:9
diag_100 = 6.0
aspect_w = 16.0
aspect_h = 9.0
w100 = diag_100 * ((aspect_w**2 / (aspect_w**2 + aspect_h**2)) ** 0.5)
h100 = w100 * (aspect_h / aspect_w)

# Scaling for removal (ordered: 25%, 50%, 100%)
percent_list = [25, 50, 100]
scale_map = {
    25: 0.25,    # 1/4 size
    50: 0.50,    # 1/2 size
    100: 1.0,    # Original
}

# Methods and optimization types
METHODS = ["FPS", "ANTI_FPS", "RANDOM"]
OPT_TYPES = ["topo", "stat", "density"]


def find_removal_file(dataset: str, pct: int, method: str, opt_type: str):
    """Find the optimized CSV file for removal."""
    if pct == 100:
        # Original data
        return DATA_DIR / f"{dataset}.csv"
    
    # Removal data
    pct_label = f"{pct}%"
    filename = f"final_{opt_type}_opt.csv"
    p = BASE_DIR / "Removal" / pct_label / method / dataset / filename
    
    if p.exists():
        return p
    return None


def create_scatterplot_figure(dataset: str, method: str, opt_type: str, point_sets: dict, counts: dict):
    """Create scatterplot figure with scaled display sizes."""
    
    widths_inches = [scale_map[p] * w100 for p in percent_list]
    heights_inches = [scale_map[p] * h100 for p in percent_list]
    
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
        pts = point_sets.get(pct)
        
        if pts is None or pts.size == 0:
            ax.text(0.5, 0.5, 'missing', ha='center', va='center', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% (0)", fontsize=10, pad=5)
        else:
            # Plot points
            ax.scatter(pts[:, 0], pts[:, 1], s=10, c='k', alpha=0.7)
            
            # Set data limits with padding
            xmin, xmax = pts[:, 0].min(), pts[:, 0].max()
            ymin, ymax = pts[:, 1].min(), pts[:, 1].max()
            dx = (xmax - xmin) * 0.05 if xmax > xmin else 1.0
            dy = (ymax - ymin) * 0.05 if ymax > ymin else 1.0
            ax.set_xlim(xmin - dx, xmax + dx)
            ax.set_ylim(ymin - dy, ymax + dy)
            
            # Equal aspect ratio for the data
            ax.set_aspect('equal')
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% ({counts[pct]})", fontsize=10, pad=5)
        
        # Move to next subplot position
        current_x += widths_inches[i] + spacing
    
    fig.suptitle(f"{dataset} — Removal: {method} — {opt_type}_opt — Scatterplots (scaled sizes)",
                 fontsize=12, y=0.95)
    
    return fig


def create_persistence_figure(dataset: str, method: str, opt_type: str, point_sets: dict, counts: dict):
    """Create persistence diagram figure with uniform sizes."""
    
    if ripser is None or plot_diagrams is None:
        return None
    
    # All subplots at 100% size
    widths_persistence = [w100 for _ in percent_list]
    heights_persistence = [h100 for _ in percent_list]
    
    spacing = 0.5
    total_w = sum(widths_persistence) + spacing * (len(percent_list) - 1)
    max_h = max(heights_persistence) + 1.0
    
    fig = plt.figure(figsize=(total_w, max_h))
    
    # Manually position each subplot
    current_x = 0
    for i, pct in enumerate(percent_list):
        left = current_x / total_w
        width = widths_persistence[i] / total_w
        bottom = 0.5 - (heights_persistence[i] / max_h) / 2
        height = heights_persistence[i] / max_h
        
        ax = fig.add_axes([left, bottom, width, height])
        pts = point_sets.get(pct)
        
        if pts is None or pts.size == 0:
            ax.text(0.5, 0.5, 'missing', ha='center', va='center', transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{pct}% (0)", fontsize=10, pad=5)
        else:
            try:
                dgms = ripser(pts)['dgms']
                plot_diagrams(dgms, show=False, ax=ax)
                ax.set_title(f"{pct}% ({counts[pct]})", fontsize=10, pad=5)
            except Exception as e:
                ax.text(0.5, 0.5, f'err: {e}', ha='center', va='center',
                       transform=ax.transAxes, fontsize=8)
                ax.set_xticks([])
                ax.set_yticks([])
        
        current_x += widths_persistence[i] + spacing
    
    fig.suptitle(f"{dataset} — Removal: {method} — {opt_type}_opt — Persistence Diagrams",
                 fontsize=12, y=0.95)
    
    return fig


def process_dataset(dataset: str):
    """Process one dataset - create visualizations for all method/opt combinations."""
    
    print(f"\n{'='*70}")
    print(f"  Processing dataset: {dataset.upper()}")
    print(f"{'='*70}")
    
    for method in METHODS:
        for opt_type in OPT_TYPES:
            print(f"\n  Method: {method}, Optimization: {opt_type}")
            
            # Load point sets
            point_sets = {}
            counts = {}
            
            for pct in percent_list:
                f = find_removal_file(dataset, pct, method, opt_type)
                
                if f is None:
                    print(f"    Warning: missing {pct}%")
                    point_sets[pct] = None
                    counts[pct] = 0
                    continue
                
                try:
                    df = pd.read_csv(f)
                    if 'x' in df.columns and 'y' in df.columns:
                        pts = df[['x', 'y']].to_numpy()
                    else:
                        pts = df.iloc[:, 0:2].to_numpy()
                    
                    point_sets[pct] = pts
                    counts[pct] = pts.shape[0]
                    print(f"    Loaded {pct}%: {counts[pct]} points from {f.name}")
                    
                except Exception as e:
                    print(f"    Failed to load {f}: {e}")
                    point_sets[pct] = None
                    counts[pct] = 0
            
            # Create scatterplot figure
            fig_scatter = create_scatterplot_figure(dataset, method, opt_type, point_sets, counts)
            out_scatter = OUT_DIR / f"{dataset}_removal_{method}_{opt_type}_scatter.png"
            fig_scatter.savefig(out_scatter, dpi=300)
            plt.close(fig_scatter)
            print(f"    Saved: {out_scatter.name}")
            
            # Create persistence diagram figure
            fig_persist = create_persistence_figure(dataset, method, opt_type, point_sets, counts)
            if fig_persist is not None:
                out_persist = OUT_DIR / f"{dataset}_removal_{method}_{opt_type}_persist.png"
                fig_persist.savefig(out_persist, dpi=300)
                plt.close(fig_persist)
                print(f"    Saved: {out_persist.name}")
            else:
                print(f"    Skipped persistence (ripser/persim not available)")


def main():
    """Process all datasets."""
    
    print("="*70)
    print("  REMOVAL VISUALIZATION: ALL METHODS AND OPTIMIZATIONS")
    print("="*70)
    print(f"\nDatasets: {len(DATASETS)}")
    print(f"Methods: {', '.join(METHODS)}")
    print(f"Optimizations: {', '.join(OPT_TYPES)}")
    print(f"Percentages: {', '.join(map(str, percent_list))}")
    print(f"\nDisplay scaling:")
    for pct in percent_list:
        print(f"  {pct}%: {scale_map[pct]}x size")
    print(f"\nOutput directory: {OUT_DIR}")
    
    for dataset in DATASETS:
        process_dataset(dataset)
    
    print(f"\n{'='*70}")
    print("  ALL DATASETS PROCESSED")
    print(f"{'='*70}")
    print(f"\nVisualization files saved in: {OUT_DIR}/")
    print(f"Format: {{dataset}}_removal_{{method}}_{{opt_type}}_{{scatter|persist}}.png")


if __name__ == "__main__":
    main()
