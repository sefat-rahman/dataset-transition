# Restore Script: Revert to Pre-Coverage-Objective State
# 
# Run this script if you need to undo Option B implementation
# and return to the original simple MIN(error) selection logic.
#
# Usage: python restore_before_coverage.py

import shutil
from pathlib import Path

def restore_backups():
    """Restore backup files to original locations."""
    
    print("=" * 70)
    print("RESTORE SCRIPT: Reverting to Pre-Coverage-Objective State")
    print("=" * 70)
    print()
    
    # Define backup mappings
    backups = [
        ("tda_privacy_analyzer.py.BACKUP_BEFORE_COVERAGE", "tda_privacy_analyzer.py"),
        ("tda_privacy/core/models.py.BACKUP_BEFORE_COVERAGE", "tda_privacy/core/models.py"),
    ]
    
    # Restore each file
    for backup_file, original_file in backups:
        backup_path = Path(backup_file)
        original_path = Path(original_file)
        
        if not backup_path.exists():
            print(f"[WARN] Backup not found: {backup_file}")
            continue
        
        print(f"Restoring: {original_file}")
        shutil.copy2(backup_path, original_path)
        print(f"  [OK] Restored from {backup_file}")
    
    print()
    print("=" * 70)
    print("RESTORE COMPLETE")
    print("=" * 70)
    print()
    print("Files restored to pre-Option B state:")
    print("  - tda_privacy_analyzer.py")
    print("  - tda_privacy/core/models.py")
    print()
    print("Next steps:")
    print("  1. Delete (if exists): tda_privacy/metrics/displacement_coverage.py")
    print("  2. Re-run tests to verify: python test_incremental.py")
    print("=" * 70)

if __name__ == "__main__":
    try:
        restore_backups()
    except Exception as e:
        print(f"[ERROR] Restore failed: {e}")
        import traceback
        traceback.print_exc()
