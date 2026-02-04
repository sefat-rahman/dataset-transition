"""
Coverage-aware frame selection for displacement optimization.

Uses direct jump error as empirical benchmark with weighted scoring:
  score = displacement_weight × displacement_score + error_weight × error_score

This ensures uniform displacement across points while controlling error growth.
"""
import numpy as np
from typing import List, Dict, Optional
from tda_privacy.core import PerturbationFrame, ErrorMetrics


def calculate_displacement_score(
    perturbed_data: np.ndarray,
    original_data: np.ndarray,
    target_displacement: float,
    min_coverage_factor: float,
    scale: float,
    previous_data: np.ndarray = None
) -> float:
    """
    Calculate displacement quality score with monotonic displacement enforcement.
    
    Strategy:
    1. Ensure displacements are MONOTONIC (always increasing from original, never backtracking)
    2. Calculate coverage (% of points meeting minimum threshold)
    3. Heavily penalize frames where points moved backwards
    4. Reward uniformity and progress toward target
    
    Args:
        perturbed_data: Perturbed dataset
        original_data: Original dataset
        target_displacement: Target displacement percentage
        min_coverage_factor: Minimum displacement as fraction of target (e.g., 0.25 = 25%)
        scale: Data scale (min(x_span, y_span))
        previous_data: Data from previous stage (for monotonicity check)
    
    Returns:
        Displacement score (higher is better, range ~0-2)
    """
    # Calculate per-point displacements FROM ORIGINAL (cumulative)
    displacement_vectors = perturbed_data - original_data
    displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
    
    # Convert to percentages
    displacement_percentages = (displacement_magnitudes / scale) * 100
    
    # CRITICAL: Check monotonicity if we have previous stage data
    if previous_data is not None:
        previous_displacement_vectors = previous_data - original_data
        previous_displacement_magnitudes = np.linalg.norm(previous_displacement_vectors, axis=1)
        previous_displacement_percentages = (previous_displacement_magnitudes / scale) * 100
        
        # Calculate how many points moved backwards (displacement decreased)
        backwards_mask = displacement_percentages < previous_displacement_percentages
        num_backwards = np.sum(backwards_mask)
        backwards_fraction = num_backwards / len(displacement_percentages)
        
        # Heavy penalty for backwards movement
        if backwards_fraction > 0.1:  # More than 10% points moved backwards
            # Severe penalty - this frame is bad
            return 0.1 * (1.0 - backwards_fraction)  # Score close to 0
        elif backwards_fraction > 0:
            # Small penalty for minor backwards movement
            monotonic_penalty = 1.0 - (backwards_fraction * 2.0)  # Reduce score proportionally
        else:
            # Perfect monotonicity - small bonus
            monotonic_penalty = 1.05
    else:
        # First stage - no previous data, so perfect monotonicity
        monotonic_penalty = 1.0
    
    # Calculate minimum required displacement
    min_required = target_displacement * min_coverage_factor
    
    # Coverage: fraction of points meeting minimum
    coverage = np.mean(displacement_percentages >= min_required)
    
    # Minimum displacement across all points (ensures no point is left behind)
    min_displacement = np.min(displacement_percentages)
    
    # Median displacement (robust measure of central tendency)
    median_displacement = np.median(displacement_percentages)
    
    # STRATEGY 1: Coverage-based scoring
    # Reward high coverage, penalize low coverage
    MIN_ACCEPTABLE_COVERAGE = 0.5  # At least 50% of points should meet minimum
    if coverage < MIN_ACCEPTABLE_COVERAGE:
        # Penalty proportional to coverage
        coverage_score = coverage / MIN_ACCEPTABLE_COVERAGE
    else:
        # Bonus for exceeding minimum
        coverage_score = 1.0 + (coverage - MIN_ACCEPTABLE_COVERAGE)
    
    # STRATEGY 2: Minimum displacement component
    # Ensure even the worst point is making progress
    min_score = min_displacement / min_required if min_required > 0 else 0.0
    min_score = min(min_score, 1.0)  # Cap at 1.0
    
    # STRATEGY 3: Overall displacement quality
    # Median displacement normalized by target
    median_score = median_displacement / target_displacement
    
    # Combined score with weights:
    # - 40% from coverage 
    # - 30% from minimum displacement (no stragglers)
    # - 30% from median (overall progress)
    # - MULTIPLIED by monotonic_penalty (enforces forward-only movement)
    displacement_score = (
        0.4 * coverage_score +
        0.3 * min_score +
        0.3 * median_score
    ) * monotonic_penalty
    
    return displacement_score


def calculate_error_score(
    current_error: float,
    benchmark_error: float,
    stage_number: int,
    total_stages: int,
    error_budget_factor: float,
    use_staged_budget: bool
) -> float:
    """
    Calculate error quality score with staged budgeting.
    
    Args:
        current_error: Current error value
        benchmark_error: Direct jump benchmark error
        stage_number: Current stage (1-indexed)
        total_stages: Total number of stages for this target
        error_budget_factor: Fraction of benchmark allowed (e.g., 0.35 = 35%)
        use_staged_budget: Whether to scale budget with stage progress
    
    Returns:
        Error score (higher is better, range approximately [0, 1])
    """
    if benchmark_error == 0:
        # Avoid division by zero
        return 1.0 if current_error == 0 else 0.0
    
    # Calculate budget
    max_allowed_error = benchmark_error * error_budget_factor
    
    if use_staged_budget:
        # Scale budget with stage progress
        stage_progress = stage_number / total_stages
        staged_budget = max_allowed_error * stage_progress
    else:
        # Use full budget at all stages
        staged_budget = max_allowed_error
    
    # Avoid division by zero
    if staged_budget == 0:
        return 1.0 if current_error == 0 else 0.0
    
    # Error ratio relative to budget
    error_ratio = current_error / staged_budget
    
    # Score: 1.0 if error = 0, decreases as error increases
    # Still positive even if exceeding budget (soft constraint)
    error_score = 1.0 / (1.0 + error_ratio)
    
    return error_score


def select_best_frame_with_coverage(
    candidates: List[PerturbationFrame],
    error_type: str,
    original_data: np.ndarray,
    target_displacement: float,
    benchmark_error: float,
    stage_number: int,
    total_stages: int,
    scale: float,
    error_budget_factor: float = 0.35,
    min_coverage_factor: float = 0.25,
    displacement_weight: float = 2.0,
    error_weight: float = 1.0,
    use_staged_budget: bool = True,
    previous_data: np.ndarray = None
) -> PerturbationFrame:
    """
    Select best frame using coverage-aware optimization with monotonic displacement.
    
    Score = displacement_weight × displacement_score + error_weight × error_score
    
    Args:
        candidates: List of candidate frames
        error_type: Which error type to optimize ('topological', 'statistical', 'density')
        original_data: Original dataset (for displacement calculation)
        target_displacement: Target displacement percentage
        benchmark_error: Direct jump benchmark error for this error type
        stage_number: Current stage number
        total_stages: Total stages for this target
        scale: Data scale for displacement calculation
        error_budget_factor: Fraction of benchmark error allowed (default: 0.35)
        min_coverage_factor: Minimum displacement per point (default: 0.25 = 25% of target)
        displacement_weight: Weight for displacement in scoring (default: 2.0)
        error_weight: Weight for error in scoring (default: 1.0)
        use_staged_budget: Whether to scale error budget with progress (default: True)
        previous_data: Data from previous stage for monotonicity check (default: None)
    
    Returns:
        Best frame according to weighted scoring
    """
    if not candidates:
        raise ValueError("No candidates provided")
    
    best_score = -float('inf')
    best_frame = None
    
    for candidate in candidates:
        # Calculate displacement score WITH monotonicity check
        disp_score = calculate_displacement_score(
            candidate.data,
            original_data,
            target_displacement,
            min_coverage_factor,
            scale,
            previous_data  # Pass previous stage data for monotonicity check
        )
        
        # Get error for this error type
        current_error = getattr(candidate.error_metrics, f"{error_type}_error")
        
        # Calculate error score
        err_score = calculate_error_score(
            current_error,
            benchmark_error,
            stage_number,
            total_stages,
            error_budget_factor,
            use_staged_budget
        )
        
        # Combined score
        combined_score = displacement_weight * disp_score + error_weight * err_score
        
        if combined_score > best_score:
            best_score = combined_score
            best_frame = candidate
    
    return best_frame


def select_best_frames_with_coverage(
    all_candidates: Dict[str, List[PerturbationFrame]],
    original_data: np.ndarray,
    target_displacement: float,
    benchmarks: Dict[str, float],
    stage_number: int,
    total_stages: int,
    scale: float,
    error_budget_factor: float = 0.35,
    min_coverage_factor: float = 0.25,
    displacement_weight: float = 2.0,
    error_weight: float = 1.0,
    use_staged_budget: bool = True,
    previous_frames: Dict[str, PerturbationFrame] = None,
    verbose: bool = True
) -> Dict[str, PerturbationFrame]:
    """
    Select best frame for each error type using coverage-aware optimization.
    
    Args:
        all_candidates: Dict mapping error_type → list of candidate frames
        original_data: Original dataset
        target_displacement: Target displacement percentage
        benchmarks: Dict mapping error_type → benchmark error
        stage_number: Current stage number
        total_stages: Total stages for this target
        scale: Data scale
        error_budget_factor: Fraction of benchmark allowed
        min_coverage_factor: Minimum displacement per point
        displacement_weight: Weight for displacement (param1)
        error_weight: Weight for error (param2)
        use_staged_budget: Whether to scale budget with progress
        previous_frames: Previous stage frames for monotonicity check (default: None)
        verbose: Whether to print selection details
    
    Returns:
        Dict mapping error_type → best frame
    """
    best_frames = {}
    
    for error_type in ['topological', 'statistical', 'density']:
        if error_type not in all_candidates or not all_candidates[error_type]:
            raise ValueError(f"No candidates for {error_type}")
        
        benchmark_error = benchmarks.get(error_type, float('inf'))
        
        # Get previous data for this error type (for monotonicity check)
        previous_data = None
        if previous_frames and error_type in previous_frames:
            previous_data = previous_frames[error_type].data
        
        best_frame = select_best_frame_with_coverage(
            candidates=all_candidates[error_type],
            error_type=error_type,
            original_data=original_data,
            target_displacement=target_displacement,
            benchmark_error=benchmark_error,
            stage_number=stage_number,
            total_stages=total_stages,
            scale=scale,
            error_budget_factor=error_budget_factor,
            min_coverage_factor=min_coverage_factor,
            displacement_weight=displacement_weight,
            error_weight=error_weight,
            use_staged_budget=use_staged_budget,
            previous_data=previous_data  # Pass for monotonicity check
        )
        
        best_frames[error_type] = best_frame
        
        if verbose:
            # Calculate and print metrics for selected frame
            current_error = getattr(best_frame.error_metrics, f"{error_type}_error")
            
            disp_score = calculate_displacement_score(
                best_frame.data, original_data, target_displacement,
                min_coverage_factor, scale, previous_data
            )
            
            err_score = calculate_error_score(
                current_error, benchmark_error, stage_number, total_stages,
                error_budget_factor, use_staged_budget
            )
            
            combined = displacement_weight * disp_score + error_weight * err_score
            
            # Calculate coverage details
            displacement_vectors = best_frame.data - original_data
            displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
            displacement_percentages = (displacement_magnitudes / scale) * 100
            min_required = target_displacement * min_coverage_factor
            coverage = np.mean(displacement_percentages >= min_required)
            median_disp = np.median(displacement_percentages)
            
            print(f"  {error_type.capitalize()}:")
            print(f"    Iteration: {best_frame.iteration}")
            print(f"    Displacement score: {disp_score:.4f} (coverage={coverage:.1%}, median={median_disp:.2f}%)")
            print(f"    Error score: {err_score:.4f} (error={current_error:.6f}, budget={benchmark_error * error_budget_factor:.6f})")
            print(f"    Combined score: {combined:.4f}")
    
    return best_frames
