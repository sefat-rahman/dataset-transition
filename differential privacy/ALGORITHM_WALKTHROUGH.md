# 🔍 COMPLETE ALGORITHM WALKTHROUGH - HOW TARGET DISPLACEMENT IS ACHIEVED

**Date:** November 17, 2025  
**Purpose:** Step-by-step guide to understanding the displacement algorithm

---

## 📚 **HOW TO READ THE CODE - READING ORDER**

### **Step 1: Start Here - Entry Point**
```
📂 diff_privacy_monotonic.py (or diff_privacy.py)
   ↓
   Read lines 1-166
   Focus on: main() function (lines 29-160)
```

**What to understand:**
- Configuration setup
- Target displacements: [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
- Stage increment: 0.5%
- Iterations per stage: 15

**Key code to read:**

```python
# Lines 46-62 in diff_privacy_monotonic.py
target_displacements = [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]
stage_increment = 0.5  # Build up in 0.5% increments
iterations_per_stage = 15  # Iterations per 0.5% stage

config = AnalysisConfig(
    target_displacements=target_displacements,
    stage_increment=stage_increment,
    iterations_per_stage=iterations_per_stage,
    direction_method='monotonic_growth',  # 70% outward + 30% random
    save_visualizations=True,
    output_dir='results_monotonic'
)

# Creates analyzer
analyzer = TDAPrivacyAnalyzer(config)

# Runs analysis for all datasets
analyzer.run_sequential_analysis_for_all_datasets(data_dir)
```

---

### **Step 2: Main Analyzer Class**
```
📂 tda_privacy_analyzer.py
   ↓
   Read: Lines 1-100 (imports and initialization)
   Read: Lines 437-550 (run_complete_analysis - THE MAIN LOOP)
   Read: Lines 195-430 (run_stage_optimization - THE CORE)
```

**What to understand:**
- How stages are built incrementally
- How 3 independent paths (topological, statistical, density) evolve
- How Pareto selection works
- How adaptive refinement works

---

### **Step 3: Configuration & Data Structures**
```
📂 tda_privacy/core/models.py
   ↓
   Read: Lines 82-160 (AnalysisConfig class)
   Read: Lines 1-80 (Data structures: PerturbationFrame, ErrorMetrics, etc.)
```

**What to understand:**
- How configuration is structured
- How stage sequences are calculated
- Data structures used throughout

---

### **Step 4: Perturbation Engine**
```
📂 tda_privacy/perturbation/engine.py
   ↓
   Read: Lines 1-150 (PerturbationEngine class)
   Read: generate_perturbation() method
   Read: apply_perturbation() method
```

**What to understand:**
- How perturbations are generated
- How direction methods work (uniform vs monotonic_growth)
- How displacement is calculated

---

### **Step 5: Direction Methods**
```
📂 tda_privacy/perturbation/direction.py
   ↓
   Read: generate_uniform_directions() (old method)
   Read: generate_monotonic_growth_directions() (new method)
```

**What to understand:**
- Uniform: Pure random directions
- Monotonic: 70% outward from center + 30% random

---

### **Step 6: Pareto Selection**
```
📂 pareto_selection.py
   ↓
   Read: Lines 1-200 (complete file)
   Focus on: select_pareto_best() function
```

**What to understand:**
- How Pareto fronts are computed
- How best frames are selected for each error type

---

### **Step 7: Adaptive Refinement**
```
📂 adaptive_refinement.py
   ↓
   Read: Lines 1-191 (complete file)
   Focus on: refine_underperformers() function
```

**What to understand:**
- How underperforming points are identified
- How deficit-based refinement works
- How error tolerance is enforced

---

## 🔄 **THE COMPLETE ALGORITHM - DETAILED WORKFLOW**

### **ALGORITHM OVERVIEW**

```
For each TARGET displacement (1%, 2.5%, 5%, 10%, 15%, 20%):
    ↓
    Calculate STAGES needed (target / stage_increment)
    Example: 5.0% / 0.5% = 10 stages
    ↓
    For each STAGE (0.5%, 1.0%, 1.5%, ..., 5.0%):
        ↓
        GENERATE Phase: Create candidate perturbations
        ↓
        EVALUATE Phase: Calculate errors
        ↓
        SELECT Phase: Pareto optimization
        ↓
        REFINE Phase: Adaptive refinement
        ↓
        STORE Phase: Save best frames
    ↓
    SAVE Phase: Export final CSVs
```

---

## 📊 **DETAILED ALGORITHM - STEP BY STEP**

### **PHASE 0: INITIALIZATION**

**File:** `tda_privacy_analyzer.py`, lines 69-120

```python
def load_and_initialize(self, data_path):
    """Load dataset and compute baseline metrics"""
    
    # 1. Load CSV data
    self.original_data = pd.read_csv(data_path)[['x', 'y']].values
    
    # 2. Calculate data scale (for percentage calculations)
    x_span = np.max(self.original_data[:, 0]) - np.min(self.original_data[:, 0])
    y_span = np.max(self.original_data[:, 1]) - np.min(self.original_data[:, 1])
    self.scale = min(x_span, y_span)  # Reference scale
    
    # 3. Compute baseline metrics (original data)
    self.baseline_diagram = topology_analyzer.compute_persistent_diagram(original_data)
    self.baseline_stats = stats_analyzer.compute_statistics(original_data)
    self.baseline_density = density_analyzer.compute_density_map(original_data)
    
    # 4. Store baselines in error tracker
    self.error_tracker.set_baseline(
        data=original_data,
        diagram=baseline_diagram,
        stats=baseline_stats,
        density=baseline_density
    )
```

**What happens:**
- Loads your dataset (e.g., `circle.csv`)
- Calculates scale for percentage conversion
- Computes baseline: persistence diagrams, statistics, density maps
- These baselines are used to calculate errors for all future perturbations

---

### **PHASE 1: TARGET LOOP**

**File:** `tda_privacy_analyzer.py`, lines 437-550

```python
def run_complete_analysis(self):
    """Main analysis loop"""
    
    # Loop through each target displacement
    for target_displacement in [1.0, 2.5, 5.0, 10.0, 15.0, 20.0]:
        
        print(f"TARGET DISPLACEMENT: {target_displacement}%")
        
        # Calculate stages needed
        # Example: 5.0% target with 0.5% increment = 10 stages
        stage_sequence = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
        
        # Initialize: Start from original data
        previous_frames = None
        
        # Loop through each stage
        for stage_idx, current_stage_displacement in enumerate(stage_sequence):
            
            # RUN STAGE OPTIMIZATION (see next phase)
            stage_result = self.run_stage_optimization(
                stage_number=stage_idx + 1,
                target_displacement=current_stage_displacement,
                previous_frames=previous_frames
            )
            
            # Update previous_frames for next stage
            previous_frames = {
                'topological': stage_result.best_frames['topological'].data,
                'statistical': stage_result.best_frames['statistical'].data,
                'density': stage_result.best_frames['density'].data
            }
            
            # Save CSV only for FINAL stage
            if stage_idx == len(stage_sequence) - 1:
                self._save_displacement_data(...)
```

**What happens:**
- Loops through each target: 1%, 2.5%, 5%, 10%, 15%, 20%
- For each target, calculates stage sequence
- Example for 5% target:
  ```
  Stage 1: 0% → 0.5%
  Stage 2: 0.5% → 1.0%
  Stage 3: 1.0% → 1.5%
  ...
  Stage 10: 4.5% → 5.0% ← FINAL (saved to CSV)
  ```
- Each stage builds on the previous stage's best result
- Only the FINAL stage is saved to disk

---

### **PHASE 2: STAGE OPTIMIZATION**

**File:** `tda_privacy_analyzer.py`, lines 195-430

```python
def run_stage_optimization(self, stage_number, target_displacement, previous_frames):
    """
    Optimize for a single stage (e.g., 0.5% → 1.0%)
    
    Args:
        stage_number: Current stage (1, 2, 3, ...)
        target_displacement: Target for this stage (e.g., 1.0%)
        previous_frames: Best frames from previous stage (or None if stage 1)
    """
    
    print(f"Stage {stage_number}: Target {target_displacement}%")
    
    # STEP 1: GENERATE CANDIDATES
    # =========================================
    all_frames = []
    
    for iteration in range(self.config.iterations_per_stage):  # 15 iterations
        
        # Generate 3 perturbations (one per error type)
        for error_type in ['topological', 'statistical', 'density']:
            
            # Get starting point (original or previous stage's best)
            if previous_frames is None:
                base_data = self.original_data  # Stage 1: start from original
            else:
                base_data = previous_frames[error_type]  # Subsequent: build on previous
            
            # GENERATE PERTURBATION (see Phase 3)
            perturbed_data = self.perturbation_engine.generate_perturbation(
                base_data=base_data,
                target_displacement_pct=target_displacement,
                scale=self.scale
            )
            
            # CALCULATE ERRORS (see Phase 4)
            errors = self.error_tracker.calculate_all_errors(perturbed_data)
            
            # Create frame
            frame = PerturbationFrame(
                stage=stage_number,
                iteration=iteration,
                error_type=error_type,
                data=perturbed_data,
                error_metrics=errors
            )
            
            all_frames.append(frame)
    
    # Total frames generated: 15 iterations × 3 error types = 45 frames
    
    
    # STEP 2: PARETO SELECTION (see Phase 5)
    # =========================================
    best_frames = select_pareto_best(
        frames=all_frames,
        original_data=self.original_data,
        scale=self.scale,
        target_displacement=target_displacement
    )
    # Returns: {'topological': best_frame, 'statistical': best_frame, 'density': best_frame}
    
    
    # STEP 3: ADAPTIVE REFINEMENT (see Phase 6)
    # =========================================
    refined_frames = refine_all_paths(
        best_frames=best_frames,
        original_data=self.original_data,
        target_displacement=target_displacement,
        scale=self.scale,
        error_tracker=self.error_tracker
    )
    
    
    # STEP 4: RETURN RESULT
    # =========================================
    return StageResult(
        stage_number=stage_number,
        target_displacement=target_displacement,
        best_frames=refined_frames
    )
```

**What happens:**
- Generates 45 candidate perturbations (15 iterations × 3 error types)
- Each candidate tries to achieve the target displacement
- Selects best candidates using Pareto optimization
- Refines selected candidates with adaptive refinement
- Returns 3 best frames (one per error type)

---

### **PHASE 3: PERTURBATION GENERATION**

**File:** `tda_privacy/perturbation/engine.py`, lines 50-150

```python
def generate_perturbation(self, base_data, target_displacement_pct, scale):
    """
    Generate a perturbed version of the data
    
    Args:
        base_data: Starting point (original or previous stage's result)
        target_displacement_pct: Target displacement % (e.g., 1.0%)
        scale: Data scale for percentage conversion
    
    Returns:
        Perturbed data with target displacement
    """
    
    # STEP 1: Convert percentage to absolute magnitude
    # =========================================
    target_magnitude = (target_displacement_pct / 100.0) * scale
    # Example: 1.0% of scale=50 → 0.5 absolute units
    
    
    # STEP 2: Generate directions for each point
    # =========================================
    if self.direction_method == 'uniform':
        # Pure random directions
        directions = generate_uniform_directions(n_points=len(base_data))
        # Each point gets a random unit vector
        
    elif self.direction_method == 'monotonic_growth':
        # 70% outward + 30% random (prevents cancellation)
        directions = generate_monotonic_growth_directions(
            data=base_data,
            outward_weight=0.7,
            random_weight=0.3
        )
    
    
    # STEP 3: Apply perturbations
    # =========================================
    perturbed_data = base_data.copy()
    
    for i in range(len(base_data)):
        # Move point in its direction by target magnitude
        perturbed_data[i] = base_data[i] + directions[i] * target_magnitude
    
    
    # STEP 4: Verify actual displacement
    # =========================================
    actual_displacements = np.linalg.norm(perturbed_data - base_data, axis=1)
    mean_displacement = np.mean(actual_displacements)
    mean_displacement_pct = (mean_displacement / scale) * 100
    
    print(f"  Generated: Target {target_displacement_pct}%, "
          f"Actual {mean_displacement_pct:.2f}%")
    
    return perturbed_data
```

**What happens:**
- Converts target percentage to absolute distance
- Generates direction for each point (uniform or monotonic)
- Moves each point in its direction by the target magnitude
- Verifies actual displacement achieved

**Key insight:**
- **Target displacement is a GOAL, not guaranteed**
- Actual displacement depends on:
  - Direction method
  - Random seed
  - Point distribution
- Typical range: ±10% of target (e.g., 5% target → 4.5%-5.5% actual)

---

### **PHASE 4: DIRECTION GENERATION**

**File:** `tda_privacy/perturbation/direction.py`

#### **A. Uniform Random Directions**

```python
def generate_uniform_directions(n_points):
    """
    Generate pure random unit directions
    
    Returns:
        Array of shape (n_points, 2) with unit vectors
    """
    
    # Generate random 2D vectors
    directions = np.random.randn(n_points, 2)
    
    # Normalize to unit length
    norms = np.linalg.norm(directions, axis=1, keepdims=True)
    directions = directions / norms
    
    return directions
    # Each point gets random direction: ↗, ↖, ↙, ↘, →, ←, ↑, ↓, etc.
```

**Problem with uniform:**
- Points can move in opposite directions
- Displacement can cancel out
- Example: Point A moves right 5 units, Point B moves left 5 units → net displacement 0

#### **B. Monotonic Growth Directions**

```python
def generate_monotonic_growth_directions(data, outward_weight=0.7, random_weight=0.3):
    """
    Generate directions that are 70% outward from center + 30% random
    
    This prevents cancellation and ensures consistent growth
    
    Args:
        data: Current data points
        outward_weight: Weight for outward component (default: 0.7)
        random_weight: Weight for random component (default: 0.3)
    """
    
    n_points = len(data)
    
    # STEP 1: Calculate data center
    center = np.mean(data, axis=0)
    # Example: center = [50, 50]
    
    
    # STEP 2: Calculate outward directions (from center)
    outward_directions = data - center
    # Point at (60, 70) → direction = (10, 20) → points outward
    
    # Normalize
    norms = np.linalg.norm(outward_directions, axis=1, keepdims=True)
    outward_directions = outward_directions / norms
    # Now unit vectors pointing outward from center
    
    
    # STEP 3: Generate random component
    random_directions = np.random.randn(n_points, 2)
    random_norms = np.linalg.norm(random_directions, axis=1, keepdims=True)
    random_directions = random_directions / random_norms
    
    
    # STEP 4: Combine: 70% outward + 30% random
    combined = outward_weight * outward_directions + random_weight * random_directions
    
    # Normalize final direction
    final_norms = np.linalg.norm(combined, axis=1, keepdims=True)
    final_directions = combined / final_norms
    
    return final_directions
```

**Why monotonic is better:**
- All points move generally outward
- Prevents cancellation
- Ensures minimum displacement
- Still has randomness for diversity

**Visual example:**
```
Uniform Random:           Monotonic Growth:
      ↗  ↙                      ↗  ↗
    ↖  * ↘                    ↗  *  ↘
      ↙  ↗                      ↘  ↘
  (cancels out)            (all outward)
```

---

### **PHASE 5: ERROR CALCULATION**

**File:** `tda_privacy/metrics/error_tracking.py`, lines 118-180

```python
def calculate_all_errors(self, perturbed_data):
    """
    Calculate errors for all three metrics
    
    Args:
        perturbed_data: Current perturbed dataset
    
    Returns:
        ErrorMetrics object with three error values
    """
    
    # TOPOLOGICAL ERROR
    # =========================================
    current_diagram = self.topology_analyzer.compute_persistent_diagram(perturbed_data)
    
    topological_error = self.topology_analyzer.calculate_combined_topological_distance(
        self._baseline_diagram,  # Original
        current_diagram          # Perturbed
    )
    # Returns: (bottleneck_H0 + bottleneck_H1 + wasserstein_H0 + wasserstein_H1) / 4
    
    
    # STATISTICAL ERROR
    # =========================================
    current_stats = self.stats_analyzer.compute_statistics(perturbed_data)
    
    statistical_error = self.stats_analyzer.calculate_statistical_distance(
        self._baseline_stats,  # Original
        current_stats          # Perturbed
    )
    # Returns: weighted distance of mean, std, correlation
    
    
    # DENSITY ERROR
    # =========================================
    current_density = self.density_analyzer.compute_density_map(perturbed_data)
    
    density_error = self.density_analyzer.calculate_density_distance(
        self._baseline_density,  # Original
        current_density          # Perturbed
    )
    # Returns: MAE on 50×50 grid
    
    
    return ErrorMetrics(
        topological_error=topological_error,
        statistical_error=statistical_error,
        density_error=density_error
    )
```

**What happens:**
- Computes current metrics for perturbed data
- Compares with baseline (original data)
- Returns 3 error values (lower is better)

---

### **PHASE 6: PARETO SELECTION**

**File:** `pareto_selection.py`, lines 50-150

```python
def select_pareto_best(frames, original_data, scale, target_displacement):
    """
    Select best frames using Pareto optimization
    
    For each error type (topological, statistical, density):
        1. Filter frames for that error type
        2. Calculate displacement vs error trade-off
        3. Find Pareto front (non-dominated solutions)
        4. Select best from front (highest displacement)
    
    Args:
        frames: List of 45 candidate frames
        original_data: Original dataset
        scale: Data scale
        target_displacement: Target for this stage
    
    Returns:
        Dict with 3 best frames (one per error type)
    """
    
    best_frames = {}
    
    for error_type in ['topological', 'statistical', 'density']:
        
        # STEP 1: Filter frames for this error type
        type_frames = [f for f in frames if f.error_type == error_type]
        # 15 frames for this error type
        
        
        # STEP 2: Calculate metrics for each frame
        candidates = []
        for frame in type_frames:
            
            # Calculate actual displacement from original
            displacements = np.linalg.norm(frame.data - original_data, axis=1)
            mean_displacement = np.mean(displacements)
            displacement_pct = (mean_displacement / scale) * 100
            
            # Get error for this error type
            if error_type == 'topological':
                error = frame.error_metrics.topological_error
            elif error_type == 'statistical':
                error = frame.error_metrics.statistical_error
            else:
                error = frame.error_metrics.density_error
            
            candidates.append({
                'frame': frame,
                'displacement': displacement_pct,
                'error': error
            })
        
        
        # STEP 3: Find Pareto front
        pareto_front = []
        
        for i, cand_i in enumerate(candidates):
            is_dominated = False
            
            # Check if any other candidate dominates this one
            for j, cand_j in enumerate(candidates):
                if i == j:
                    continue
                
                # cand_j dominates cand_i if:
                # - cand_j has higher displacement AND
                # - cand_j has lower or equal error
                if (cand_j['displacement'] >= cand_i['displacement'] and 
                    cand_j['error'] <= cand_i['error'] and
                    (cand_j['displacement'] > cand_i['displacement'] or 
                     cand_j['error'] < cand_i['error'])):
                    is_dominated = True
                    break
            
            if not is_dominated:
                pareto_front.append(cand_i)
        
        print(f"  Pareto front for {error_type}: {len(pareto_front)}/15 candidates")
        
        
        # STEP 4: Select best from Pareto front
        # Choose the one with HIGHEST displacement
        best = max(pareto_front, key=lambda x: x['displacement'])
        
        best_frames[error_type] = best['frame']
        
        print(f"  Selected: displacement={best['displacement']:.2f}%, "
              f"error={best['error']:.6f}")
    
    return best_frames
```

**What happens:**
- For each error type, finds Pareto-optimal solutions
- Pareto front = solutions where you can't improve one metric without worsening another
- Selects the solution with highest displacement from the front

**Pareto visualization:**
```
      Error
        ↑
        |  ×      ← Dominated (low displacement, high error)
        |     ×   ← Dominated (medium displacement, medium error)
        |  ●──●──●  ← PARETO FRONT (best trade-offs)
        |          ●  ← SELECTED (highest displacement on front)
        └──────────→ Displacement
```

---

### **PHASE 7: ADAPTIVE REFINEMENT**

**File:** `adaptive_refinement.py`, lines 12-145

```python
def refine_underperformers(best_frame, error_type, original_data, 
                          target_displacement, scale, error_tracker):
    """
    Refine points that didn't reach target displacement
    
    Strategy:
    1. Find points below 50% of target (underperformers)
    2. Calculate deficit for each
    3. Apply 50% of deficit as additional perturbation
    4. Try 5 random directions, keep best
    5. Verify error doesn't spike
    6. Repeat up to 5 times
    
    Args:
        best_frame: Selected frame from Pareto front
        error_type: Which error type ('topological', 'statistical', 'density')
        original_data: Original dataset
        target_displacement: Target % for this stage
        scale: Data scale
        error_tracker: For error calculation
    """
    
    refined_data = best_frame.data.copy()
    current_error = getattr(best_frame.error_metrics, f"{error_type}_error")
    
    print(f"  Refining {error_type} path:")
    print(f"    Target: {target_displacement:.1f}%")
    
    
    for attempt in range(5):  # Max 5 refinement attempts
        
        # STEP 1: Find underperformers
        # =========================================
        
        # Calculate per-point displacement from original
        displacement_vectors = refined_data - original_data
        displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
        displacement_percentages = (displacement_magnitudes / scale) * 100
        
        # Find points below 50% of target
        threshold = target_displacement * 0.5
        underperformer_indices = np.where(displacement_percentages < threshold)[0]
        
        if len(underperformer_indices) == 0:
            print(f"    ✓ All points above {threshold:.2f}% threshold")
            break
        
        print(f"    Attempt {attempt + 1}/5: {len(underperformer_indices)} points "
              f"below {threshold:.2f}%")
        
        
        # STEP 2: Refine each underperformer
        # =========================================
        improved_count = 0
        
        for idx in underperformer_indices:
            current_disp = displacement_percentages[idx]
            
            # Calculate deficit (how far behind target)
            deficit = target_displacement - current_disp
            # Example: target=5%, current=2% → deficit=3%
            
            # Apply 50% of deficit
            refinement_pct = deficit * 0.5  # 1.5%
            refinement_magnitude = (refinement_pct / 100.0) * scale
            
            # Try 5 random directions
            best_position = refined_data[idx].copy()
            best_displacement = current_disp
            
            for trial in range(5):
                # Random direction
                direction = np.random.randn(2)
                direction /= np.linalg.norm(direction)
                
                # Apply refinement
                new_position = refined_data[idx] + direction * refinement_magnitude
                
                # Calculate new displacement
                new_disp_vector = new_position - original_data[idx]
                new_disp_magnitude = np.linalg.norm(new_disp_vector)
                new_disp_pct = (new_disp_magnitude / scale) * 100
                
                # Keep best
                if new_disp_pct > best_displacement:
                    best_position = new_position
                    best_displacement = new_disp_pct
            
            # Apply best improvement
            if best_displacement > current_disp:
                refined_data[idx] = best_position
                improved_count += 1
        
        print(f"      → Improved {improved_count}/{len(underperformer_indices)} points")
        
        
        # STEP 3: Verify error tolerance
        # =========================================
        if improved_count > 0:
            refined_errors = error_tracker.calculate_all_errors(refined_data)
            new_error = getattr(refined_errors, f"{error_type}_error")
            
            # Allow error to increase by max 25%
            if new_error > current_error * 1.25:
                print(f"      ✗ Error spike ({new_error:.6f} > "
                      f"{current_error * 1.25:.6f}), reverting")
                refined_data = best_frame.data.copy()
                break
            else:
                print(f"      ✓ Error OK ({new_error:.6f})")
                current_error = new_error
    
    # Create refined frame
    final_errors = error_tracker.calculate_all_errors(refined_data)
    refined_frame = PerturbationFrame(
        stage=best_frame.stage,
        iteration=best_frame.iteration,
        error_type=error_type,
        data=refined_data,
        error_metrics=final_errors
    )
    
    return refined_frame
```

**What happens:**
- Identifies points that didn't reach target displacement
- Applies additional perturbation (50% of deficit)
- Ensures error doesn't increase too much (max 25% increase allowed)
- Results in more uniform displacement across all points

**Visual example:**
```
Before Refinement:           After Refinement:
Point 1: 7% ✓               Point 1: 7% ✓
Point 2: 5% ✓               Point 2: 5% ✓
Point 3: 2% ✗ (too low)     Point 3: 4.5% ✓ (refined)
Point 4: 8% ✓               Point 4: 8% ✓
Point 5: 1% ✗ (too low)     Point 5: 3.5% ✓ (refined)
```

---

### **PHASE 8: SAVING RESULTS**

**File:** `tda_privacy_analyzer.py`, lines 872-930

```python
def _save_displacement_data(self, target_displacement, best_frames, is_final_stage):
    """
    Save CSV files for FINAL stage only
    
    Args:
        target_displacement: Target % (e.g., 5.0%)
        best_frames: Dict with 3 refined frames
        is_final_stage: True only for last stage
    """
    
    if not is_final_stage:
        return  # Don't save intermediate stages
    
    # Create output folder
    displacement_dir = f"{self.config.output_dir}/displacement_{target_displacement:.1f}%"
    os.makedirs(displacement_dir, exist_ok=True)
    
    # Save CSV for each error type
    for error_type in ['topological', 'statistical', 'density']:
        data = best_frames[error_type].data
        
        # Save CSV
        df = pd.DataFrame(data, columns=['x', 'y'])
        csv_path = f"{displacement_dir}/{dataset_name}_{target_displacement:.1f}%_{error_type}.csv"
        df.to_csv(csv_path, index=False)
        
        print(f"  [SAVED] {csv_path}")
        
        # Save visualization
        if self.config.save_visualizations:
            self._create_displacement_visualization(...)
```

**What happens:**
- Only final stage of each target is saved
- 3 CSVs saved per target per dataset
- Example for circle dataset at 5% target:
  ```
  results_monotonic/displacement_5.0%/
    ├── circle_5.0%_topological.csv
    ├── circle_5.0%_statistical.csv
    ├── circle_5.0%_density.csv
    ├── circle_5.0%_topological.png
    ├── circle_5.0%_statistical.png
    └── circle_5.0%_density.png
  ```

---

## 🎯 **SUMMARY: HOW TARGET DISPLACEMENT IS ACHIEVED**

### **The Complete Process:**

1. **INITIALIZATION**
   - Load dataset
   - Compute baseline metrics
   - Calculate data scale

2. **TARGET LOOP** (for each: 1%, 2.5%, 5%, 10%, 15%, 20%)
   - Calculate stage sequence
   - Example for 5%: [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

3. **STAGE LOOP** (for each stage: 0.5% → 1.0% → ... → target)
   
   **A. GENERATE** (45 candidates)
   - 15 iterations × 3 error types
   - Each starts from previous stage's best
   - Directions: 70% outward + 30% random (monotonic_growth)
   - Magnitude: Target displacement percentage
   
   **B. EVALUATE** (calculate errors)
   - Topological: Bottleneck + Wasserstein distances
   - Statistical: Weighted distance (mean, std, correlation)
   - Density: MAE on grid
   
   **C. SELECT** (Pareto optimization)
   - Find Pareto front for each error type
   - Select highest displacement from front
   - Results: 3 best frames
   
   **D. REFINE** (adaptive refinement)
   - Find underperformers (< 50% of target)
   - Apply deficit-based perturbation
   - Verify error tolerance (max +25%)
   - Results: 3 refined frames
   
   **E. STORE** (update for next stage)
   - Save frames in memory
   - Use as starting point for next stage

4. **SAVE** (final stage only)
   - Export 3 CSVs (topological, statistical, density)
   - Generate visualizations

---

## 📖 **RECOMMENDED READING ORDER**

1. ✅ **Start:** `diff_privacy_monotonic.py` (lines 1-166)
2. ✅ **Main loop:** `tda_privacy_analyzer.py` (lines 437-550)
3. ✅ **Stage optimization:** `tda_privacy_analyzer.py` (lines 195-430)
4. ✅ **Perturbation:** `tda_privacy/perturbation/engine.py` (lines 50-150)
5. ✅ **Directions:** `tda_privacy/perturbation/direction.py` (complete file)
6. ✅ **Errors:** `tda_privacy/metrics/error_tracking.py` (lines 118-180)
7. ✅ **Pareto:** `pareto_selection.py` (complete file)
8. ✅ **Refinement:** `adaptive_refinement.py` (complete file)
9. ✅ **Saving:** `tda_privacy_analyzer.py` (lines 872-930)

---

## 🔑 **KEY INSIGHTS**

### **Target Displacement is NOT Guaranteed:**
- Target is a GOAL, not an exact requirement
- Actual displacement varies due to:
  - Random directions
  - Pareto trade-offs
  - Error tolerance constraints
- Typical: ±10% of target (e.g., 5% → 4.5%-5.5%)

### **Three Independent Paths:**
- Topological, statistical, density optimize separately
- Each has its own evolution
- Results in 3 different perturbed datasets per target

### **Incremental Growth:**
- Builds up gradually (0.5% steps)
- Each stage builds on previous
- Prevents large jumps that spike errors

### **Quality Control:**
- Pareto optimization ensures best trade-offs
- Adaptive refinement ensures uniform displacement
- Error tolerance prevents quality degradation

---

## 💡 **PRACTICAL EXAMPLE: 5% TARGET ON CIRCLE**

```
Stage 1: 0% → 0.5%
  Generate: 45 candidates (15 iter × 3 types)
  Pareto: Select 3 best
  Refine: Improve underperformers
  Result: 3 frames at ~0.5% displacement

Stage 2: 0.5% → 1.0%
  Start from: Stage 1's 3 best frames
  Generate: 45 new candidates
  Pareto: Select 3 best
  Refine: Improve underperformers
  Result: 3 frames at ~1.0% displacement

... (Stages 3-9) ...

Stage 10: 4.5% → 5.0%
  Start from: Stage 9's 3 best frames
  Generate: 45 new candidates
  Pareto: Select 3 best
  Refine: Improve underperformers
  Result: 3 frames at ~5.0% displacement
  ✅ SAVE: circle_5.0%_topological.csv
  ✅ SAVE: circle_5.0%_statistical.csv
  ✅ SAVE: circle_5.0%_density.csv
```

Each CSV contains ~142 points (same as original circle dataset), but perturbed to achieve ~5% displacement while minimizing the respective error type.

---

**Now you know the COMPLETE algorithm! 🎉**

Read the files in the recommended order to understand the implementation details.
