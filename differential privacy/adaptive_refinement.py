"""
Adaptive refinement for underperforming points.

Re-perturbs points that fall below displacement threshold with deficit-based magnitude.
"""
import numpy as np
from typing import Dict
from tda_privacy.core import PerturbationFrame, ErrorMetrics
from tda_privacy.metrics import ErrorTracker


def refine_underperformers(
    best_frame: PerturbationFrame,
    error_type: str,
    original_data: np.ndarray,
    target_displacement: float,
    scale: float,
    error_tracker: ErrorTracker,
    threshold_factor: float = 0.5,
    deficit_factor: float = 0.5,
    error_tolerance: float = 1.25,
    max_attempts: int = 5,
    trials_per_point: int = 5
) -> PerturbationFrame:
    """
    Refine points with low displacement through targeted re-perturbation.
    
    Strategy:
    1. Find points below 50% of target displacement
    2. Calculate deficit for each underperformer
    3. Apply 50% of deficit as perturbation magnitude
    4. Try 5 random directions, keep best that doesn't spike error
    5. Repeat until all points meet threshold or max attempts reached
    
    Args:
        best_frame: Selected frame from Pareto front
        error_type: Which error type this is optimizing for
        original_data: Original dataset
        target_displacement: Current stage target (e.g., 1.0% for stage 2)
        scale: Data scale (min(x_span, y_span))
        error_tracker: ErrorTracker instance for error calculation
        threshold_factor: Refine if below this fraction of target (default: 0.5 = 50%)
        deficit_factor: Apply this fraction of deficit (default: 0.5 = 50%)
        error_tolerance: Allow error to increase by this factor (default: 1.25 = 25%)
        max_attempts: Maximum refinement iterations (default: 5)
        trials_per_point: Random directions to try per point (default: 5)
    
    Returns:
        Refined frame with improved displacement uniformity
    """
    refined_data = best_frame.data.copy()
    current_error = getattr(best_frame.error_metrics, f"{error_type}_error")
    
    print(f"\n    Starting adaptive refinement (target: {target_displacement:.1f}%)")
    
    for attempt in range(max_attempts):
        # Calculate per-point displacement from original
        displacement_vectors = refined_data - original_data
        displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
        displacement_percentages = (displacement_magnitudes / scale) * 100
        
        # Find underperformers (below threshold_factor × target)
        threshold = target_displacement * threshold_factor
        underperformer_mask = displacement_percentages < threshold
        underperformer_indices = np.where(underperformer_mask)[0]
        
        if len(underperformer_indices) == 0:
            print(f"    ✓ All points above {threshold:.2f}% threshold")
            break
        
        print(f"    Attempt {attempt + 1}/{max_attempts}: {len(underperformer_indices)} points below {threshold:.2f}%")
        
        # Try to improve each underperformer
        improved_count = 0
        for idx in underperformer_indices:
            current_disp = displacement_percentages[idx]
            deficit = target_displacement - current_disp  # How far behind
            refinement_pct = deficit * deficit_factor  # Apply deficit_factor (50%) of deficit
            
            # Convert percentage to absolute magnitude
            refinement_magnitude = (refinement_pct / 100.0) * scale
            
            # Track best improvement for this point
            best_position = refined_data[idx].copy()
            best_displacement = current_disp
            
            # Try multiple random directions
            for trial in range(trials_per_point):
                # Generate random unit direction
                direction = np.random.randn(2)
                direction /= np.linalg.norm(direction)
                
                # Apply refinement perturbation
                new_position = refined_data[idx] + direction * refinement_magnitude
                
                # Calculate new displacement
                new_disp_vector = new_position - original_data[idx]
                new_disp_magnitude = np.linalg.norm(new_disp_vector)
                new_disp_pct = (new_disp_magnitude / scale) * 100
                
                # Keep best displacement (we'll check error after)
                if new_disp_pct > best_displacement:
                    best_position = new_position
                    best_displacement = new_disp_pct
            
            # Apply best improvement found for this point
            if best_displacement > current_disp:
                refined_data[idx] = best_position
                improved_count += 1
        
        print(f"      → Improved {improved_count}/{len(underperformer_indices)} points")
        
        # NOW check if the combined error is acceptable
        if improved_count > 0:
            refined_errors = error_tracker.calculate_all_errors(refined_data)
            new_error = getattr(refined_errors, f"{error_type}_error")
            
            # If error increased too much, revert all changes for this attempt
            if new_error > current_error * error_tolerance:
                print(f"      ✗ Error spike ({new_error:.6f} > {current_error * error_tolerance:.6f}), reverting")
                # Revert: refined_data is already updated, so we need to restore from best_frame
                refined_data = best_frame.data.copy()
                break  # Stop refinement attempts
            else:
                print(f"      ✓ Error OK ({new_error:.6f} <= {current_error * error_tolerance:.6f})")
                current_error = new_error  # Accept new error level
    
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


def refine_all_paths(
    best_frames: Dict[str, PerturbationFrame],
    original_data: np.ndarray,
    target_displacement: float,
    scale: float,
    error_tracker: ErrorTracker,
    threshold_factor: float = 0.5,
    deficit_factor: float = 0.5,
    error_tolerance: float = 1.25,
    max_attempts: int = 5
) -> Dict[str, PerturbationFrame]:
    """
    Apply adaptive refinement to all three error types.
    
    Args:
        best_frames: Dict of best frames from Pareto selection
        original_data: Original dataset
        target_displacement: Current stage target
        scale: Data scale
        error_tracker: ErrorTracker instance
        threshold_factor: Threshold for refinement (default: 0.5)
        deficit_factor: Deficit application factor (default: 0.5)
        error_tolerance: Error tolerance (default: 1.25)
        max_attempts: Max refinement attempts (default: 5)
    
    Returns:
        Dict of refined frames
    """
    refined_frames = {}
    
    for error_type in ['topological', 'statistical', 'density']:
        if error_type not in best_frames:
            continue
        
        print(f"\n  Refining {error_type} path:")
        refined_frame = refine_underperformers(
            best_frame=best_frames[error_type],
            error_type=error_type,
            original_data=original_data,
            target_displacement=target_displacement,
            scale=scale,
            error_tracker=error_tracker,
            threshold_factor=threshold_factor,
            deficit_factor=deficit_factor,
            error_tolerance=error_tolerance,
            max_attempts=max_attempts
        )
        refined_frames[error_type] = refined_frame
    
    return refined_frames
