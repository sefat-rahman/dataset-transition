"""
Pareto front optimization for displacement vs error trade-off.

Simple multi-objective optimization without weighted scoring.
"""
import numpy as np
from typing import List, Dict
from tda_privacy.core import PerturbationFrame


def calculate_displacement_metric(
    perturbed_data: np.ndarray,
    original_data: np.ndarray,
    scale: float
) -> float:
    """
    Calculate mean displacement percentage as the metric to maximize.
    
    Args:
        perturbed_data: Perturbed dataset
        original_data: Original dataset
        scale: Data scale (min(x_span, y_span))
    
    Returns:
        Mean displacement percentage
    """
    displacement_vectors = perturbed_data - original_data
    displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
    displacement_percentages = (displacement_magnitudes / scale) * 100
    return np.mean(displacement_percentages)


def find_pareto_front(
    candidates: List[PerturbationFrame],
    error_type: str,
    original_data: np.ndarray,
    scale: float
) -> List[PerturbationFrame]:
    """
    Find Pareto-optimal solutions for displacement vs error.
    
    A solution is Pareto-optimal if no other solution has both:
    - Higher displacement AND lower error
    
    Args:
        candidates: List of candidate frames
        error_type: Which error to optimize ('topological', 'statistical', 'density')
        original_data: Original dataset
        scale: Data scale
    
    Returns:
        List of non-dominated (Pareto-optimal) frames
    """
    if not candidates:
        return []
    
    pareto_front = []
    
    for candidate in candidates:
        # Calculate metrics for this candidate
        candidate_disp = calculate_displacement_metric(candidate.data, original_data, scale)
        candidate_error = getattr(candidate.error_metrics, f"{error_type}_error")
        
        # Check if dominated by any existing Pareto member
        is_dominated = False
        for pareto_member in pareto_front:
            pareto_disp = calculate_displacement_metric(pareto_member.data, original_data, scale)
            pareto_error = getattr(pareto_member.error_metrics, f"{error_type}_error")
            
            # Dominated if someone has BOTH better/equal displacement AND better/equal error
            # with at least one strictly better
            if (pareto_disp >= candidate_disp and pareto_error <= candidate_error):
                if (pareto_disp > candidate_disp or pareto_error < candidate_error):
                    is_dominated = True
                    break
        
        if not is_dominated:
            # Remove any existing members that this candidate dominates
            new_pareto = []
            for pareto_member in pareto_front:
                pareto_disp = calculate_displacement_metric(pareto_member.data, original_data, scale)
                pareto_error = getattr(pareto_member.error_metrics, f"{error_type}_error")
                
                # Keep if not dominated by candidate
                dominated_by_candidate = (
                    candidate_disp >= pareto_disp and 
                    candidate_error <= pareto_error and
                    (candidate_disp > pareto_disp or candidate_error < pareto_error)
                )
                if not dominated_by_candidate:
                    new_pareto.append(pareto_member)
            
            pareto_front = new_pareto
            pareto_front.append(candidate)
    
    return pareto_front


def select_highest_displacement(
    pareto_front: List[PerturbationFrame],
    original_data: np.ndarray,
    scale: float
) -> PerturbationFrame:
    """
    Select the Pareto-optimal solution with highest displacement.
    
    Args:
        pareto_front: List of Pareto-optimal frames
        original_data: Original dataset
        scale: Data scale
    
    Returns:
        Frame with maximum displacement
    """
    if not pareto_front:
        raise ValueError("Pareto front is empty")
    
    best_frame = None
    best_displacement = -1.0
    
    for frame in pareto_front:
        displacement = calculate_displacement_metric(frame.data, original_data, scale)
        if displacement > best_displacement:
            best_displacement = displacement
            best_frame = frame
    
    return best_frame


def select_best_frames_pareto(
    all_candidates: Dict[str, List[PerturbationFrame]],
    original_data: np.ndarray,
    scale: float,
    verbose: bool = True
) -> Dict[str, PerturbationFrame]:
    """
    Select best frame for each error type using Pareto optimization.
    
    Args:
        all_candidates: Dict mapping error_type → list of candidate frames
        original_data: Original dataset
        scale: Data scale
        verbose: Whether to print selection details
    
    Returns:
        Dict mapping error_type → best frame (highest displacement from Pareto front)
    """
    best_frames = {}
    
    # Process only the error types that were provided (allows flexible usage)
    error_types = list(all_candidates.keys())
    
    for error_type in error_types:
        if error_type not in all_candidates or not all_candidates[error_type]:
            raise ValueError(f"No candidates for {error_type}")
        
        # Find Pareto front
        pareto_front = find_pareto_front(
            all_candidates[error_type],
            error_type,
            original_data,
            scale
        )
        
        # Select highest displacement from Pareto front
        best_frame = select_highest_displacement(pareto_front, original_data, scale)
        best_frames[error_type] = best_frame
        
        if verbose:
            # Print selection details
            displacement = calculate_displacement_metric(best_frame.data, original_data, scale)
            error = getattr(best_frame.error_metrics, f"{error_type}_error")
            
            print(f"  {error_type.capitalize()}:")
            print(f"    Pareto front size: {len(pareto_front)}/{len(all_candidates[error_type])} candidates")
            print(f"    Selected iteration: {best_frame.iteration}")
            print(f"    Mean displacement: {displacement:.2f}%")
            print(f"    Error: {error:.6f}")
    
    return best_frames
