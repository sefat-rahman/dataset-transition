# 🔍 CODEBASE ANALYSIS & CLEANUP GUIDE

**Date:** November 17, 2025  
**Purpose:** Understanding entry points, identifying essential scripts, and cleanup recommendations

---

## 📊 UNDERSTANDING YOUR QUESTION

> **Your Question:** "run_topology_only.py uses run_complete_analysis() which generates frames for topology, density and stats. What are the actual differences?"

### ✅ ANSWER: You're RIGHT to be confused!

**The key insight:**
- `run_complete_analysis()` DOES generate 3 frames (topological, statistical, density)
- BUT it only saves CSVs for the FINAL stage
- The 3 CSVs saved are **identical data** but from different optimization paths

**What makes `run_topology_only.py` different is NOT the framework, but:**
1. ✅ **New topological metric** (actual bottleneck + Wasserstein vs approximation)
2. ✅ **Separate output folder** (`results_topology_only/` vs `results/`)
3. ❌ **Still generates 3 CSVs** (topological.csv, statistical.csv, density.csv)

**The reality:**
- All 3 CSVs exist, but **ONLY `topological.csv` is meaningful**
- `statistical.csv` and `density.csv` are **duplicates** (not truly optimized for those metrics with the new topology method)

---

## 🎯 ENTRY POINTS COMPARISON

### 1. **`diff_privacy.py`** - Original Entry Point
```python
Purpose: Run TDA privacy analysis with 3 optimization paths
Method: Pareto optimization + Adaptive refinement
Metrics: 
  - Topology: OLD approximation (persistence sum comparison)
  - Statistics: Weighted distance (mean, std, correlation)
  - Density: MAE on 50×50 grid
Output: results/
Stage: Incremental (0.5% steps)
Status: ✅ WORKING - Original implementation
```

**Usage:**
```powershell
python diff_privacy.py
```

**Processes:**
- All CSVs in `data/` folder
- Targets: 1%, 2.5%, 5%, 10%, 15%, 20%
- 3 independent optimization paths
- Saves 3 CSVs per displacement per dataset

---

### 2. **`diff_privacy_monotonic.py`** - Enhanced Entry Point
```python
Purpose: Same as diff_privacy.py but with monotonic growth direction
Method: Pareto + Adaptive refinement + Monotonic growth
Metrics: Same as diff_privacy.py (OLD topology approximation)
Output: results_monotonic/
Stage: Incremental (0.5% steps)
Direction: 70% outward + 30% random (prevents cancellation)
Status: ✅ WORKING - Enhanced displacement control
```

**Key Difference from `diff_privacy.py`:**
- Uses `direction_method='monotonic_growth'` instead of `'uniform'`
- Ensures minimum 25% displacement per point
- Prevents displacement cancellation

**Usage:**
```powershell
python diff_privacy_monotonic.py
```

---

### 3. **`run_topology_only.py`** - NEW Topology-Focused Entry Point
```python
Purpose: Run ONLY topology optimization with NEW actual distances
Method: Pareto + Adaptive refinement (same framework)
Metrics:
  - Topology: NEW actual bottleneck + Wasserstein (H0 + H1) ← DIFFERENT!
  - Statistics: Same calculation (but result not meaningful)
  - Density: Same calculation (but result not meaningful)
Output: results_topology_only/
Stage: Incremental (0.5% steps)
Status: ✅ WORKING - New topological metric implementation
```

**Key Differences:**
1. ✅ **Topological metric changed** - Uses actual distances from persim library
2. ✅ **Separate output folder** - `results_topology_only/`
3. ❌ **Still generates 3 CSVs** - But only topological.csv uses new metric

**Usage:**
```powershell
# Single dataset
python run_topology_only.py --dataset circle --targets 5.0 10.0

# Batch mode (6 key datasets)
python run_topology_only.py
```

---

## 🔧 HOW `run_complete_analysis()` WORKS

### Framework Flow:
```
run_complete_analysis()
    ↓
For each target (1%, 2.5%, 5%, etc.):
    ↓
    For each stage (0% → 0.5% → 1.0% → ... → target):
        ↓
        Generate 100 candidates (iterations_per_stage)
        ↓
        Calculate errors for each:
            - Topological error ← Uses TopologyAnalyzer
            - Statistical error
            - Density error
        ↓
        Pareto selection (best displacement-error trade-offs):
            - Select best frame for TOPOLOGICAL optimization
            - Select best frame for STATISTICAL optimization  
            - Select best frame for DENSITY optimization
        ↓
        Adaptive refinement (uniform displacement):
            - Refine topological frame
            - Refine statistical frame
            - Refine density frame
        ↓
        Store 3 frames in memory
    ↓
    ONLY at FINAL stage:
        Save 3 CSVs:
            - topological.csv (from topological optimization path)
            - statistical.csv (from statistical optimization path)
            - density.csv (from density optimization path)
```

### Key Points:
1. **3 Independent Paths:** Each optimization path (topo/stat/dens) evolves separately
2. **Same Framework:** All entry points use the same `run_complete_analysis()` method
3. **Final Stage Only:** CSVs saved ONLY for final displacement (e.g., 5.0%)
4. **Intermediate Stages:** Kept in memory, not saved to disk

---

## 🆕 WHAT'S DIFFERENT IN `run_topology_only.py`

### Changes Made:

#### 1. **Modified `topology.py`:**
```python
# OLD METHOD (still available as fallback):
def _calculate_bottleneck_approximation():
    return |Σpers₁ - Σpers₂| / (Σpers₁ + Σpers₂)

# NEW METHOD (used by topology-only mode):
def calculate_combined_topological_distance():
    bottleneck_h0 = persim.bottleneck(dgm1.h0, dgm2.h0)
    bottleneck_h1 = persim.bottleneck(dgm1.h1, dgm2.h1)
    wasserstein_h0 = persim.wasserstein(dgm1.h0, dgm2.h0)
    wasserstein_h1 = persim.wasserstein(dgm1.h1, dgm2.h1)
    return (bottleneck_h0 + bottleneck_h1 + wasserstein_h0 + wasserstein_h1) / 4
```

#### 2. **Modified `error_tracking.py`:**
```python
# TopologicalErrorCalculator now calls:
return self.topology_analyzer.calculate_combined_topological_distance()
# Instead of:
# return self.topology_analyzer.calculate_bottleneck_distance()
```

#### 3. **New Entry Script `run_topology_only.py`:**
- Uses same framework
- Outputs to `results_topology_only/`
- Documents that only `topological.csv` is meaningful

### What's NOT Different:
- ❌ Framework structure (still uses `run_complete_analysis()`)
- ❌ Number of CSVs generated (still 3)
- ❌ Pareto optimization logic
- ❌ Adaptive refinement logic
- ❌ Statistical metric calculation
- ❌ Density metric calculation

---

## 📁 ESSENTIAL VS NON-ESSENTIAL SCRIPTS

### 🔴 **ESSENTIAL CORE FRAMEWORK** (DO NOT DELETE)

#### Main Analyzer:
```
✅ tda_privacy_analyzer.py      [CORE] Main analysis orchestrator
✅ adaptive_refinement.py        [CORE] Adaptive refinement logic
✅ pareto_selection.py           [CORE] Pareto front selection
```

#### TDA Privacy Package (`tda_privacy/`):
```
✅ tda_privacy/__init__.py
✅ tda_privacy/core/
    ✅ models.py               [CORE] Data structures
    ✅ data_loader.py          [CORE] Data loading
    ✅ __init__.py
✅ tda_privacy/analysis/
    ✅ topology.py             [CORE] Topological analysis (MODIFIED for new metrics)
    ✅ statistics.py           [CORE] Statistical analysis
    ✅ density.py              [CORE] Density analysis
    ✅ __init__.py
✅ tda_privacy/perturbation/
    ✅ engine.py               [CORE] Perturbation generation
    ✅ direction.py            [CORE] Direction methods
    ✅ knn.py                  [CORE] K-NN perturbation
    ✅ __init__.py
✅ tda_privacy/metrics/
    ✅ error_tracking.py       [CORE] Error calculation (MODIFIED)
    ✅ __init__.py
✅ tda_privacy/visualization/
    ✅ quick_plots.py          [CORE] Plotting utilities
    ✅ __init__.py
```

---

### 🟢 **ESSENTIAL ENTRY POINTS** (Choose based on need)

```
✅ diff_privacy.py               [ENTRY] Original entry - OLD topology metric
✅ diff_privacy_monotonic.py     [ENTRY] Monotonic growth - OLD topology metric
✅ run_topology_only.py          [ENTRY] NEW topology metric ← YOUR NEW SCRIPT
```

**Recommendation:** Keep all 3 for comparison purposes

---

### 🟡 **UTILITY SCRIPTS** (Useful but not essential)

```
🟡 batch_key_datasets.py         [UTIL] Batch processing key datasets
🟡 batch_monotonic_analysis.py   [UTIL] Batch monotonic analysis
🟡 visualize_batch_results.py    [UTIL] Batch visualization
🟡 generate_viz_from_csv.py      [UTIL] Generate visualizations from existing CSVs
🟡 organize_by_dataset.py        [UTIL] Organize results by dataset
🟡 compare_monotonic_vs_uniform.py [UTIL] Compare direction methods
🟡 run_direct_comparison.py      [UTIL] Direct jump vs incremental comparison
```

**Recommendation:** Keep if you need batch processing and comparisons

---

### 🔵 **TEST SCRIPTS** (For development/debugging)

```
🔵 test_incremental.py           [TEST] Test incremental mode
🔵 test_direct_mode.py           [TEST] Test direct jump mode
🔵 test_coverage_objective.py    [TEST] Test coverage objective
🔵 test_coverage_simple.py       [TEST] Simple coverage test
🔵 test_multi_target_viz.py      [TEST] Multi-target visualization test
🔵 test_pareto.py                [TEST] Pareto selection test
```

**Recommendation:** Keep for debugging, delete if space is an issue

---

### 🟠 **PERIPHERAL SCRIPTS** (`peripheral_scripts/` folder)

```
🟠 peripheral_scripts/
    🟠 comparative_visualization.py  [OLD] Comparison plots
    🟠 batch_visualize.py           [OLD] Batch visualization
    🟠 debug_run.py                 [DEBUG] Debug runner
    🟠 minimal_debug.py             [DEBUG] Minimal debug
    🟠 quick_compare.py             [DEBUG] Quick comparison
    🟠 test_perturbation.py         [DEBUG] Test perturbation
    🟠 toggle_debug.py              [DEBUG] Toggle debug mode
    🟠 test_rng.py                  [DEBUG] Test random number generation
    🟠 viz.py                       [OLD] Visualization utilities
```

**Recommendation:** ⚠️ **CAN BE DELETED** - These are old/debug scripts

---

### 🔴 **DEPRECATED/BACKUP FILES** (Safe to delete)

```
❌ adaptive_refinement_CLEAN.py      [BACKUP] Clean version (already restored)
❌ adaptive_refinement.py.CORRUPTED  [BACKUP] Corrupted file
❌ tda_privacy_analyzer.py.BACKUP_BEFORE_COVERAGE [BACKUP]
❌ tda_privacy/core/models.py.BACKUP_BEFORE_COVERAGE [BACKUP]
❌ run_topological_only.py           [DUPLICATE?] Check if same as run_topology_only.py
❌ coverage_selection.py             [OLD] Coverage-based selection (replaced by Pareto)
❌ restore_before_coverage.py        [OLD] Restore script
❌ calculate_quantitative_metrics.py [OLD] Metric calculation
❌ run_breast_cancer_analysis.py     [SPECIFIC] Domain-specific (keep if needed)
```

**Recommendation:** ⚠️ **DELETE BACKUPS**, check duplicates

---

### 📝 **DOCUMENTATION FILES**

```
📄 README.md
📄 TOPOLOGY_ONLY_MODE.md          [NEW] Your new documentation
📄 CODEBASE_ANALYSIS_METRICS.md   [DOC] Metrics explanation
📄 METRICS_BALANCE_SUMMARY.md     [DOC] Balance mechanisms
📄 VISUAL_METRICS_GUIDE.md        [DOC] Visual guide
📄 ANALYSIS_INDEX.md              [DOC] Navigation
📄 INDEX.md                       [DOC] Index
📄 *.md files                     [DOC] Various documentation
```

**Recommendation:** Keep all documentation

---

## 🧹 CLEANUP RECOMMENDATIONS

### ✅ **SAFE TO DELETE:**

```bash
# Backup files
adaptive_refinement_CLEAN.py
adaptive_refinement.py.CORRUPTED
tda_privacy_analyzer.py.BACKUP_BEFORE_COVERAGE
tda_privacy/core/models.py.BACKUP_BEFORE_COVERAGE

# Old/deprecated scripts
coverage_selection.py
restore_before_coverage.py

# Peripheral/debug scripts (entire folder)
peripheral_scripts/

# Pycache
__pycache__/
tda_privacy/__pycache__/
```

### ⚠️ **CHECK BEFORE DELETING:**

```bash
# Check if duplicate
run_topological_only.py  # Compare with run_topology_only.py

# Check if still needed
calculate_quantitative_metrics.py
run_breast_cancer_analysis.py
```

### ✅ **KEEP (Essential):**

```bash
# Core framework
tda_privacy_analyzer.py
adaptive_refinement.py
pareto_selection.py
tda_privacy/ (entire package)

# Entry points
diff_privacy.py
diff_privacy_monotonic.py
run_topology_only.py

# Utilities (if you use them)
batch_key_datasets.py
batch_monotonic_analysis.py
visualize_batch_results.py
generate_viz_from_csv.py
organize_by_dataset.py

# Data
data/

# All documentation
*.md files
```

---

## 🎯 RECOMMENDED CLEANUP SCRIPT

```powershell
# Create a backup first!
mkdir ../codebase_backup
Copy-Item -Recurse . ../codebase_backup/

# Delete backup files
Remove-Item adaptive_refinement_CLEAN.py
Remove-Item adaptive_refinement.py.CORRUPTED
Remove-Item tda_privacy_analyzer.py.BACKUP_BEFORE_COVERAGE
Remove-Item tda_privacy/core/models.py.BACKUP_BEFORE_COVERAGE

# Delete deprecated scripts
Remove-Item coverage_selection.py
Remove-Item restore_before_coverage.py

# Delete peripheral scripts folder
Remove-Item -Recurse peripheral_scripts/

# Delete pycache
Remove-Item -Recurse __pycache__/
Remove-Item -Recurse tda_privacy/__pycache__/

# Check for duplicates manually
code run_topological_only.py  # Compare with run_topology_only.py
```

---

## 📊 FINAL STRUCTURE (After Cleanup)

```
differential privacy/
├── 🔴 CORE FRAMEWORK
│   ├── tda_privacy_analyzer.py
│   ├── adaptive_refinement.py
│   ├── pareto_selection.py
│   └── tda_privacy/
│       ├── core/
│       ├── analysis/
│       ├── perturbation/
│       ├── metrics/
│       └── visualization/
│
├── 🟢 ENTRY POINTS
│   ├── diff_privacy.py              (OLD topology metric)
│   ├── diff_privacy_monotonic.py    (OLD topology metric + monotonic)
│   └── run_topology_only.py         (NEW topology metric)
│
├── 🟡 UTILITIES
│   ├── batch_key_datasets.py
│   ├── batch_monotonic_analysis.py
│   ├── visualize_batch_results.py
│   ├── generate_viz_from_csv.py
│   └── organize_by_dataset.py
│
├── 🔵 TESTS (optional)
│   ├── test_*.py
│
├── 📁 DATA & RESULTS
│   ├── data/
│   ├── results/
│   ├── results_monotonic/
│   └── results_topology_only/
│
└── 📄 DOCUMENTATION
    └── *.md files
```

---

## 🎓 SUMMARY OF YOUR QUESTION

### Q: "What are the differences between entry points?"

**A:** The entry points differ in:

| Entry Point | Topology Metric | Direction Method | Output Folder |
|------------|----------------|-----------------|---------------|
| `diff_privacy.py` | OLD (approximation) | Uniform random | `results/` |
| `diff_privacy_monotonic.py` | OLD (approximation) | Monotonic growth | `results_monotonic/` |
| `run_topology_only.py` | **NEW (actual distances)** | Uniform random | `results_topology_only/` |

**All three:**
- Use the same framework (`run_complete_analysis()`)
- Generate 3 CSVs (topological, statistical, density)
- Use Pareto optimization + Adaptive refinement
- Process datasets incrementally (0.5% steps)

**The ONLY real difference in `run_topology_only.py`:**
- ✅ New topological error calculation (4 actual distances averaged)
- ❌ NOT a different framework or optimization method

---

## ✅ NEXT STEPS

1. **Backup your codebase** before any cleanup
2. **Compare `run_topological_only.py` with `run_topology_only.py`** - might be duplicate
3. **Delete backup files** (safe)
4. **Delete `peripheral_scripts/`** (if not needed)
5. **Keep all 3 entry points** for comparison
6. **Test after cleanup** to ensure nothing breaks

---

## 📞 QUESTIONS TO ANSWER BEFORE CLEANUP

1. ❓ Do you still need `run_breast_cancer_analysis.py`? (domain-specific)
2. ❓ Is `run_topological_only.py` same as `run_topology_only.py`? (check for duplicate)
3. ❓ Do you need test scripts (`test_*.py`) for debugging?
4. ❓ Do you use any batch processing scripts regularly?

Let me know and I can help with the cleanup!
