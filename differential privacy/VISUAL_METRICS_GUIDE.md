# 📊 VISUAL GUIDE: Metrics & Balance Mechanisms

## PART 1: THREE ERROR METRICS VISUALIZED

```
┌────────────────────────────────────────────────────────────────┐
│  TOPOLOGICAL METRIC                                            │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Original Data:        Displaced Data:                         │
│    ●─●─●               ● ● ●                                   │
│   ╱ │ ╲              ╱   ╲                                     │
│  ●  │  ●            ●     ●                                    │
│   ╲ │ ╱              ╲   ╱                                     │
│    ●─●                 ● ●                                     │
│                                                                │
│  H1 Cycles: 2          H1 Cycles: 1  ← Lost one cycle!        │
│                                                                │
│  Persistence Diagram:                                          │
│  death                 death                                   │
│    ↑                     ↑                                     │
│    │  ×                  │  ×                                  │
│    │     ×               │                                     │
│    └──────→ birth        └──────→ birth                        │
│                                                                │
│  Error = |Σpers₁ - Σpers₂| / (Σpers₁ + Σpers₂)                │
│        = 0.045  (5% displacement example)                      │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│  STATISTICAL METRIC                                            │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Original:                  Displaced:                         │
│  Mean:   (54.3, 47.8)       Mean:   (54.5, 47.4)              │
│  Std:    (16.8, 26.9)       Std:    (18.1, 27.9)              │
│  Corr:   -0.064             Corr:   -0.034                     │
│                                                                │
│  Differences:                                                  │
│    Δmean_x =  0.2                                              │
│    Δmean_y = -0.4                                              │
│    Δstd_x  =  1.3                                              │
│    Δstd_y  =  1.0                                              │
│    Δcorr   =  0.030                                            │
│                                                                │
│  Weighted Error:                                               │
│    = (1.0×0.2 + 1.0×0.4 + 1.0×1.3 + 1.0×1.0 + 2.0×0.03) / 6   │
│    = 0.052  (5% displacement example)                          │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│  DENSITY METRIC                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Original Density (50×50 grid):                                │
│  ┌──────────────────┐    Each cell = count of points          │
│  │ 0 0 1 2 1 0 ... │                                           │
│  │ 0 1 3 5 3 1 ... │    Example cell (i,j):                   │
│  │ 1 2 5 8 5 2 ... │    Original:  8 points                   │
│  │ 1 3 5 8 5 3 ... │    Displaced: 6 points                   │
│  │ ...              │    Difference: |8-6| = 2                 │
│  └──────────────────┘                                          │
│                                                                │
│  Displaced Density (same grid):                                │
│  ┌──────────────────┐                                          │
│  │ 0 1 1 1 2 0 ... │                                           │
│  │ 1 1 2 4 4 1 ... │                                           │
│  │ 0 2 4 6 6 3 ... │                                           │
│  │ 1 2 4 6 6 2 ... │                                           │
│  │ ...              │                                           │
│  └──────────────────┘                                          │
│                                                                │
│  MAE = mean(|orig[i,j] - disp[i,j]|) over all 2,500 cells     │
│      = 0.096  (5% displacement example)                        │
└────────────────────────────────────────────────────────────────┘
```

---

## PART 2: PARETO FRONT VISUALIZATION

```
┌────────────────────────────────────────────────────────────────┐
│  PARETO OPTIMIZATION: Displacement vs Error Trade-off          │
└────────────────────────────────────────────────────────────────┘

  Error
    ↑
    │
0.15│       ×  ×  ×  ×  ×  ×     ← DOMINATED REGION
    │                            (higher error, same/lower displacement)
    │          ×  ×  ×  ×
    │
0.10│    ×                       
    │         ○──○──○──○──○──★  ← PARETO FRONT (non-dominated)
    │        ╱                   ★ = SELECTED (max displacement)
    │       ╱                    
    │      ╱
0.05│     ○                      
    │    ╱
    │   ╱   ×  ×  ×  ×  ×  ×     ← DOMINATED REGION
    │  ╱                         (lower displacement, same/higher error)
    │ ○
    │╱
    └──────────────────────────────────────────────────→ Displacement
    0    0.5%    1.0%    1.5%    2.0%    2.5%    3.0%


Legend:
  × = Dominated candidate (removed from consideration)
  ○ = Pareto-optimal candidate (kept in front)
  ★ = Selected solution (highest displacement on front)

Pareto Condition:
  A dominates B if:
    - A.displacement ≥ B.displacement  AND
    - A.error ≤ B.error
    - At least one inequality is strict

Result:
  Keep: All solutions where no other is strictly better on both
  Select: Among kept solutions, choose maximum displacement
```

---

## PART 3: ADAPTIVE REFINEMENT PROCESS

```
┌────────────────────────────────────────────────────────────────┐
│  BEFORE REFINEMENT (Non-uniform displacement)                  │
└────────────────────────────────────────────────────────────────┘

  Target: 1.0% displacement per point
  
  Point Displacements:
  ●────────────────────────────────→  1.05%  ✓ Above threshold
  ●───────────────────────────→      0.98%  ✓ Above threshold
  ●──────────────→                   0.45%  ✗ Below threshold (refine!)
  ●──────────────────────────────→   1.12%  ✓ Above threshold
  ●────────────→                     0.38%  ✗ Below threshold (refine!)
  ●────────────────────────────────→ 1.15%  ✓ Above threshold
  ●─────────────→                    0.52%  ✗ Below threshold (refine!)
  ●──────────────────────────→       0.92%  ✓ Above threshold
  
  Threshold = 0.5% (50% of target)
  Underperformers: 3 points (0.45%, 0.38%, 0.52%)


┌────────────────────────────────────────────────────────────────┐
│  REFINEMENT CALCULATION                                        │
└────────────────────────────────────────────────────────────────┘

  Example: Point with 0.45% current displacement
  
  Deficit = target - current = 1.0% - 0.45% = 0.55%
  
  Refinement magnitude = deficit × deficit_factor
                       = 0.55% × 0.5
                       = 0.275%
  
  Try 5 random directions:
    Direction 1:  →    new displacement: 0.68%  ← Best so far
    Direction 2:  ↗    new displacement: 0.72%  ← New best!
    Direction 3:  ↑    new displacement: 0.61%
    Direction 4:  ↖    new displacement: 0.70%
    Direction 5:  ←    new displacement: 0.65%
  
  Apply: Direction 2 (0.72% > 0.45%)
  
  Check: New error ≤ 1.25 × original error? ✓ Yes → Accept


┌────────────────────────────────────────────────────────────────┐
│  AFTER REFINEMENT (Uniform displacement)                       │
└────────────────────────────────────────────────────────────────┘

  Point Displacements:
  ●────────────────────────────────→  1.05%  ✓
  ●───────────────────────────→      0.98%  ✓
  ●──────────────────────→            0.72%  ✓ Improved from 0.45%
  ●──────────────────────────────→   1.12%  ✓
  ●──────────────────→                0.65%  ✓ Improved from 0.38%
  ●────────────────────────────────→ 1.15%  ✓
  ●──────────────────────→            0.79%  ✓ Improved from 0.52%
  ●──────────────────────────→       0.92%  ✓
  
  All points now ≥ 0.5% threshold ✓
  Std dev: 0.19% (very uniform!)
```

---

## PART 4: INCREMENTAL GROWTH PATH

```
┌────────────────────────────────────────────────────────────────┐
│  INCREMENTAL GROWTH: 0% → 5.0% in 10 stages                    │
└────────────────────────────────────────────────────────────────┘

Stage  Target  Action                    Cumulative Error
─────  ──────  ─────────────────────     ─────────────────
  0     0.0%   [Original Data]           Error: 0.000
                     ↓
  1     0.5%   +0.5% from stage 0        Error: 0.005
                     ↓
  2     1.0%   +0.5% from stage 1        Error: 0.012
                     ↓
  3     1.5%   +0.5% from stage 2        Error: 0.021
                     ↓
  4     2.0%   +0.5% from stage 3        Error: 0.028
                     ↓
  5     2.5%   +0.5% from stage 4        Error: 0.034
                     ↓
  6     3.0%   +0.5% from stage 5        Error: 0.038
                     ↓
  7     3.5%   +0.5% from stage 6        Error: 0.041
                     ↓
  8     4.0%   +0.5% from stage 7        Error: 0.044
                     ↓
  9     4.5%   +0.5% from stage 8        Error: 0.047
                     ↓
 10     5.0%   +0.5% from stage 9        Error: 0.052 ✓ Final


Key Points:
  ✓ Perturbation: Applied from CURRENT stage (+0.5% each time)
  ✓ Error: Measured from ORIGINAL (cumulative)
  ✓ Optimization: Pareto + Refinement at EACH stage
  ✓ Result: Gradual error growth (not exponential!)


Compare with DIRECT JUMP (0% → 5% in one shot):
  Stage  Target  Action                    Cumulative Error
  ─────  ──────  ─────────────────────     ─────────────────
    0     0.0%   [Original Data]           Error: 0.000
                       ↓
    1     5.0%   +5.0% from stage 0        Error: 0.089 ✗ Much higher!
  
  Without incremental growth → 70% more error!
```

---

## PART 5: THREE INDEPENDENT EVOLUTIONARY PATHS

```
┌────────────────────────────────────────────────────────────────┐
│  EVOLUTIONARY TREE: One Original → Three Specialized Outputs   │
└────────────────────────────────────────────────────────────────┘

                        ORIGINAL DATA
                              │
                  ┌───────────┼───────────┐
                  │           │           │
            TOPOLOGICAL   STATISTICAL   DENSITY
                  │           │           │
               Stage 1     Stage 1     Stage 1
            (optimize    (optimize    (optimize
             topo err)    stat err)    dens err)
                  │           │           │
               Stage 2     Stage 2     Stage 2
                  │           │           │
               Stage 3     Stage 3     Stage 3
                  │           │           │
                 ...         ...         ...
                  │           │           │
               Stage 10    Stage 10    Stage 10
                  │           │           │
                  ↓           ↓           ↓
           topological.csv statistical.csv density.csv
           
           5% displacement  5% displacement  5% displacement
           Min topo error   Min stat error   Min dens error
           0.045            0.052            0.096


Independence Ensures:
  ✓ Specialized optimization for each property
  ✓ No compromise between different goals
  ✓ User chooses based on application needs


Example Use Cases:
  • Topological.csv → Preserve shape features (cycles, holes)
  • Statistical.csv → Preserve summary statistics (mean, std, corr)
  • Density.csv → Preserve visual appearance (heatmap similarity)
```

---

## PART 6: COMPLETE WORKFLOW DIAGRAM

```
┌────────────────────────────────────────────────────────────────┐
│  COMPLETE WORKFLOW: One Stage                                  │
└────────────────────────────────────────────────────────────────┘

┌─────────────┐
│ INPUT       │  Current stage data (from previous stage or original)
│ Stage N     │
└──────┬──────┘
       │
       │  For each error type (topological/statistical/density):
       │
       ├──────────────────────────────────┐
       │                                  │
       ▼                                  ▼
┌────────────────┐              ┌────────────────┐
│ Generate 100   │              │ Generate 100   │  ...
│ Candidates     │              │ Candidates     │
│ (Topological)  │              │ (Statistical)  │
└───────┬────────┘              └───────┬────────┘
        │                               │
        ▼                               ▼
┌────────────────┐              ┌────────────────┐
│ Calculate      │              │ Calculate      │
│ Errors vs      │              │ Errors vs      │
│ Original       │              │ Original       │
└───────┬────────┘              └───────┬────────┘
        │                               │
        ▼                               ▼
┌────────────────────────────────────────────────┐
│              PARETO SELECTION                  │
│  • Find non-dominated solutions               │
│  • Select max displacement from front         │
└───────────────────┬────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────┐
│           ADAPTIVE REFINEMENT                  │
│  • Find underperformers (<50% target)         │
│  • Apply deficit-based perturbation           │
│  • Check error tolerance (≤25% increase)      │
└───────────────────┬────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────┐
│              SAVE RESULTS                      │
│  • Update current_data for next stage         │
│  • Store metrics and displacement stats       │
└────────────────────┬───────────────────────────┘
                     │
                     ▼
              Next Stage or Final Output


Time Complexity:
  • Candidates: O(100 × N)  where N = number of points
  • Pareto: O(100²)  worst case (usually much less)
  • Refinement: O(underperformers × 5 × max_attempts)
  
Total per stage: ~1-2 seconds for 142 points
Total for 5% (10 stages): ~10-20 seconds
```

---

## PART 7: METRICS COMPARISON TABLE

```
┌─────────────────────────────────────────────────────────────────────┐
│  METRIC PERFORMANCE ACROSS DISPLACEMENT LEVELS                      │
└─────────────────────────────────────────────────────────────────────┘

Displacement │  Topological  │  Statistical  │   Density     │
   Level     │     Error     │     Error     │    Error      │
─────────────┼───────────────┼───────────────┼───────────────┤
             │               │               │               │
    1.0%     │    0.007      │    0.019      │    0.048      │
             │  ████░░░░░░   │  ██████░░░░   │  ███████████░ │
             │  Excellent    │  Excellent    │  Good         │
             │               │               │               │
    2.5%     │    0.019      │    0.042      │    0.075      │
             │  ██████░░░░   │  ██████████░  │  ███████████  │
             │  Excellent    │  Good         │  Good         │
             │               │               │               │
    5.0%     │    0.045      │    0.052      │    0.096      │
             │  ██████████░  │  ███████████░ │  ███████████  │
             │  Good         │  Good         │  Acceptable   │
             │               │               │               │
   10.0%     │    0.091      │    0.105      │    0.106      │
             │  ███████████  │  ███████████  │  ███████████  │
             │  Moderate     │  Moderate     │  Moderate     │
             │               │               │               │
   15.0%     │    0.132      │    0.189      │    0.111      │
             │  ████████████ │  ████████████ │  ███████████░ │
             │  Significant  │  Significant  │  Moderate     │
             │               │               │               │
   20.0%     │    0.162      │    0.211      │    0.112      │
             │  ████████████ │  ████████████ │  ███████████░ │
             │  Significant  │  Significant  │  Moderate     │
             │               │               │               │
─────────────┴───────────────┴───────────────┴───────────────┘

Observations:
  ✓ Density error plateaus at higher displacements (most robust)
  ✓ Statistical error grows fastest (most sensitive)
  ✓ Topological error moderate growth
  ✓ All errors manageable up to ~10% displacement
```

---

## SUMMARY

```
┌──────────────────────────────────────────────────────────────┐
│  KEY MECHANISMS                                              │
└──────────────────────────────────────────────────────────────┘

  1. PARETO OPTIMIZATION
     ↓
     Maximize displacement WITHOUT degrading error
     (Parameter-free multi-objective optimization)

  2. ADAPTIVE REFINEMENT
     ↓
     Ensure uniform displacement (no weak points)
     (Deficit-based targeted perturbation)

  3. INCREMENTAL GROWTH
     ↓
     Control cumulative error (small careful steps)
     (0.5% stages from 0% to target)

  4. INDEPENDENT PATHS
     ↓
     Specialize for different properties
     (Topology / Statistics / Density)

            ↓
     
  RESULT: High Privacy + Preserved Utility + Uniform Distribution
```
