"""
Batch visualization script for all weather year transitions.

Processes all transition folders in Results/weather_transitions/ and creates
enhanced comparison visualizations for each.

Usage:
    python visualize_all_weather_transitions.py
    python visualize_all_weather_transitions.py --base-dir Results/weather_transitions
"""

import argparse
import sys
from pathlib import Path
from visualize_weather_transitions import visualize_transition


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Batch visualization for all weather year transitions'
    )
    parser.add_argument('--base-dir', type=str, 
                       default='Results/weather_transitions',
                       help='Base directory containing transition folders')
    parser.add_argument('--output', type=str, default='comparison_viz',
                       help='Output subdirectory name (default: comparison_viz)')
    parser.add_argument('--specific', type=str, nargs='+',
                       help='Process only specific transitions (e.g., 2006_to_2007 2007_to_2008)')
    
    return parser.parse_args()


def main():
    """Main function."""
    args = parse_args()
    
    base_dir = Path(args.base_dir)
    
    if not base_dir.exists():
        print(f"Error: Base directory not found: {base_dir}")
        sys.exit(1)
    
    # Find all transition directories
    if args.specific:
        transition_dirs = [base_dir / name for name in args.specific]
        # Validate they exist
        for td in transition_dirs:
            if not td.exists():
                print(f"Warning: Transition directory not found: {td}")
    else:
        # Auto-detect all year-to-year transition directories
        transition_dirs = sorted([d for d in base_dir.iterdir() 
                                 if d.is_dir() and '_to_' in d.name])
    
    if not transition_dirs:
        print(f"No transition directories found in {base_dir}")
        print("\nExpected format: YYYY_to_YYYY (e.g., 2006_to_2007)")
        sys.exit(1)
    
    print("=" * 70)
    print("Batch Visualization: Weather Year Transitions")
    print("=" * 70)
    print(f"\nBase directory: {base_dir}")
    print(f"Found {len(transition_dirs)} transition(s) to process:\n")
    
    for td in transition_dirs:
        print(f"  - {td.name}")
    
    print("\n" + "=" * 70)
    
    # Process each transition
    success_count = 0
    fail_count = 0
    
    for idx, transition_dir in enumerate(transition_dirs, 1):
        print(f"\n{'#' * 70}")
        print(f"Processing {idx}/{len(transition_dirs)}: {transition_dir.name}")
        print(f"{'#' * 70}\n")
        
        try:
            visualize_transition(transition_dir, args.output)
            success_count += 1
        except Exception as e:
            print(f"\n✗ Error processing {transition_dir.name}: {e}")
            import traceback
            traceback.print_exc()
            fail_count += 1
            continue
    
    # Final summary
    print("\n\n" + "=" * 70)
    print("Batch Visualization Complete!")
    print("=" * 70)
    print(f"\nSummary:")
    print(f"  ✓ Successfully processed: {success_count}")
    if fail_count > 0:
        print(f"  ✗ Failed: {fail_count}")
    print(f"  Total: {len(transition_dirs)}")
    print(f"\nOutput location: {base_dir}/<transition>/{args.output}/")
    print("\nGenerated files per transition:")
    print("  - frame_XXX_comparison.png (side-by-side comparison frames)")
    print("  - stats_*_comparison.png (5 statistical progression plots)")


if __name__ == "__main__":
    main()
