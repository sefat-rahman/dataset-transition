"""
Copy all comparison figures from individual dataset folders to a single folder.

Copies the following comparison figures (not frame-by-frame visualizations):
- comp_orig_vs_final.png
- comp_orig_vs_topo.png
- comp_orig_vs_stat.png
- comp_orig_vs_density.png
- progression_no_opt.png
- progression_topo_opt.png
- progression_stat_opt.png
- progression_density_opt.png
- addition_optimization_comparison.png

Does NOT copy:
- frame_XXX.png (individual frame visualizations)
- frame_XXX.csv (frame data files)
"""

import shutil
from pathlib import Path
import sys


def copy_comparison_figures(source_dir="Result/POINT_ADDITION", 
                           dest_dir="Result/COMPARISON_FIGURES_ADDITION"):
    """
    Copy all comparison figures to a single destination folder.
    
    Args:
        source_dir: Source directory containing dataset folders
        dest_dir: Destination directory for all comparison figures
    """
    
    source_path = Path(source_dir)
    dest_path = Path(dest_dir)
    
    # Create destination directory if it doesn't exist
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # Patterns for comparison figures (NOT frame figures)
    comparison_patterns = [
        "comp_orig_vs_*.png",
        "progression_*.png",
        "addition_optimization_comparison.png"
    ]
    
    print(f"\nCopying comparison figures from: {source_path}")
    print(f"To: {dest_path}")
    print("="*70)
    
    total_copied = 0
    datasets_processed = 0
    
    # Get all dataset directories
    dataset_dirs = sorted([d for d in source_path.iterdir() if d.is_dir()])
    
    if not dataset_dirs:
        print(f"Error: No dataset directories found in {source_path}")
        return
    
    for dataset_dir in dataset_dirs:
        dataset_name = dataset_dir.name
        files_copied = 0
        
        print(f"\nProcessing: {dataset_name}")
        
        # Copy all matching comparison figures
        for pattern in comparison_patterns:
            for src_file in dataset_dir.glob(pattern):
                # Create destination filename with dataset prefix
                dest_filename = f"{dataset_name}_{src_file.name}"
                dest_file = dest_path / dest_filename
                
                # Copy file
                shutil.copy2(src_file, dest_file)
                print(f"  [OK] {src_file.name} -> {dest_filename}")
                files_copied += 1
                total_copied += 1
        
        if files_copied > 0:
            datasets_processed += 1
            print(f"  Total: {files_copied} files copied")
        else:
            print(f"  [SKIP] No comparison figures found")
    
    print("\n" + "="*70)
    print(f"SUMMARY:")
    print(f"  Datasets processed: {datasets_processed}")
    print(f"  Total files copied: {total_copied}")
    print(f"  Destination: {dest_path.absolute()}")
    print("="*70)


def main():
    """Main execution."""
    
    # Check for custom source/destination directories
    source_dir = "Result/POINT_ADDITION"
    dest_dir = "Result/COMPARISON_FIGURES_ADDITION"
    
    if len(sys.argv) > 1:
        source_dir = sys.argv[1]
    if len(sys.argv) > 2:
        dest_dir = sys.argv[2]
    
    print("\n" + "="*70)
    print("  COPY COMPARISON FIGURES")
    print("="*70)
    
    copy_comparison_figures(source_dir, dest_dir)
    
    print("\nDone!")


if __name__ == "__main__":
    main()
