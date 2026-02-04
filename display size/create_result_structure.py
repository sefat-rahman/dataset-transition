"""
Create the new Result directory structure.

Structure:
Result_New/
├── Removal/
│   ├── 25%/ (FPS, ANTI_FPS, RANDOM)
│   └── 50%/ (FPS, ANTI_FPS, RANDOM)
└── Addition/
    ├── 125%/ (kNN, DUPLICATE)
    └── 150%/ (kNN, DUPLICATE)
"""

from pathlib import Path

def create_structure():
    """Create the complete directory structure."""
    
    base = Path("Result_New")
    
    # Removal methods and percentages
    removal_percentages = ["25%", "50%"]
    removal_methods = ["FPS", "ANTI_FPS", "RANDOM"]
    
    # Addition methods and percentages
    addition_percentages = ["125%", "150%"]
    addition_methods = ["kNN", "DUPLICATE"]
    
    # Create removal directories
    for pct in removal_percentages:
        for method in removal_methods:
            path = base / "Removal" / pct / method
            path.mkdir(parents=True, exist_ok=True)
            print(f"Created: {path}")
    
    # Create addition directories
    for pct in addition_percentages:
        for method in addition_methods:
            path = base / "Addition" / pct / method
            path.mkdir(parents=True, exist_ok=True)
            print(f"Created: {path}")
    
    print("\n" + "="*70)
    print("Directory structure created successfully!")
    print("="*70)

if __name__ == "__main__":
    create_structure()
