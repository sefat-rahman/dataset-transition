"""
Main analyzer that coordinates all components.
"""
import numpy as np
import os
from typing import Dict, List, Optional, Tuple
from tqdm import tqdm

from tda_privacy.core import AnalysisConfig, DataLoader, ErrorMetrics, PerturbationFrame, StageResult
from tda_privacy.analysis import TopologyAnalyzer, StatisticsAnalyzer, DensityAnalyzer  
from tda_privacy.perturbation import PerturbationEngine
from tda_privacy.metrics import ErrorTracker
from tda_privacy.visualization import QuickPlotter


class TDAPrivacyAnalyzer:
    """
    Main analyzer that orchestrates the complete TDA privacy analysis pipeline.
    """
    
    def __init__(self, config: AnalysisConfig):
        """
        Initialize the analyzer with configuration.
        
        Args:
            config: Analysis configuration object
        """
        self.config = config
        config.validate()  # Validate configuration
        
        # Initialize components
        self.data_loader = DataLoader()
        self.topology_analyzer = TopologyAnalyzer(config.max_homology_dimension)
        self.stats_analyzer = StatisticsAnalyzer()  
        self.density_analyzer = DensityAnalyzer(config.grid_size)
        self.perturbation_engine = PerturbationEngine(
            k_neighbors=config.k_neighbors,
            random_state=config.random_state,
            direction_method=config.direction_method  # FIX: Pass direction_method from config!
        )
        self.error_tracker = ErrorTracker(config.grid_size)
        self.plotter = QuickPlotter()
        
        # Data storage
        self.original_data = None
        self.current_data = None  # Keep for backward compatibility
        self.data_properties = None
        
        # Three separate data tracks for independent evolutionary paths
        self.current_data_topological = None
        self.current_data_statistical = None
        self.current_data_density = None
        
        # Results storage
        self.stage_results: List[StageResult] = []
        self.best_frames: Dict[str, PerturbationFrame] = {}
        
        # Comprehensive storage for all stages and frames
        self.all_stage_data: List[np.ndarray] = []  # Store data from each stage
        self.all_frames: List[List[PerturbationFrame]] = []  # Store all frames from all stages
        self.displacement_history: List[Dict[str, float]] = []  # Track displacement per stage
        self.error_progression: List[ErrorMetrics] = []  # Track error progression
        
        # Analysis history
        self.original_analysis = None
        self.final_analysis = None
        self.dataset_filename = None  # Store dataset filename for output naming
        
        # Create output directories
        os.makedirs(self.config.output_dir, exist_ok=True)
        os.makedirs(self.config.frames_dir, exist_ok=True)
        
        # Create directories for each target displacement
        for target_displacement in self.config.target_displacements:
            displacement_dir = f"{self.config.output_dir}/displacement_{target_displacement:.1f}%"
            os.makedirs(displacement_dir, exist_ok=True)
            os.makedirs(f"{displacement_dir}/frames", exist_ok=True)
            
            # If save_all_stages is enabled, create subdirectories for each stage
            if self.config.save_all_stages:
                stage_sequence = self.config.get_stage_sequence(target_displacement)
                for stage_displacement in stage_sequence[:-1]:  # Exclude final stage (saved in main dir)
                    stage_dir = f"{displacement_dir}/stage_{stage_displacement:.1f}%"
                    os.makedirs(stage_dir, exist_ok=True)
    
    def load_and_initialize(self, data_path: str) -> bool:
        """
        Load data and initialize the analysis.
        
        Args:
            data_path: Path to the CSV data file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print("Loading and initializing data...")
            
            # Store dataset filename for output naming
            self.dataset_filename = data_path
            
            # Load data
            df = self.data_loader.load_csv(data_path)
            self.original_data = df.values
            self.current_data = self.original_data.copy()
            
            # Initialize three separate data tracks for independent evolutionary paths
            self.current_data_topological = self.original_data.copy()
            self.current_data_statistical = self.original_data.copy()
            self.current_data_density = self.original_data.copy()
            
            # Calculate properties
            self.data_properties = self.data_loader.calculate_properties(self.original_data)
            
            # Set baseline for error tracking
            self.error_tracker.set_baseline(self.original_data)
            
            print(f"Loaded {self.data_properties.n_points} data points")
            print(f"X range: [{self.data_properties.x_range[0]:.2f}, {self.data_properties.x_range[1]:.2f}]")
            print(f"Y range: [{self.data_properties.y_range[0]:.2f}, {self.data_properties.y_range[1]:.2f}]")
            
            return True
            
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def run_single_perturbation_test(self, displacement_percent: float = 1.0) -> ErrorMetrics:
        """
        Run a single perturbation test to validate the system.
        
        Args:
            displacement_percent: Displacement percentage for the test
            
        Returns:
            Error metrics for the perturbation
        """
        print(f"Running single perturbation test with {displacement_percent}% displacement...")
        
        # Apply perturbation
        perturbed_data = self.perturbation_engine.apply_perturbation(
            self.original_data, 
            displacement_percent,
            self.data_properties
        )
        
        # Calculate errors
        errors = self.error_tracker.calculate_all_errors(perturbed_data)
        
        # Show results if visualization is enabled
        if self.config.save_visualizations:
            self.plotter.plot_data_comparison(
                self.original_data, 
                perturbed_data,
                f"Single Perturbation Test ({displacement_percent}%)"
            )
        
        return errors
    
    def run_stage_optimization(
        self, 
        stage_number: int, 
        target_displacement: float,
        previous_frames: Optional[Dict[str, np.ndarray]] = None
    ) -> StageResult:
        """
        Run optimization for a single incremental stage with three independent evolutionary paths.
        
        IMPORTANT: This method now applies STAGE_INCREMENT (e.g., 0.5%) from previous_frames,
        not the full target_displacement. The target_displacement is used for tracking/reporting only.
        
        Args:
            stage_number: Current stage number (1-based, resets for each target)
            target_displacement: Target cumulative displacement percentage (for reporting)
            previous_frames: Dict containing baseline data for each error type from previous stage
                           Keys: 'topological', 'statistical', 'density'
                           If None (first stage), all three use original_data
            
        Returns:
            StageResult with the best frames and statistics for all three error types
        """
        print(f"\n=== Stage {stage_number} (Target: {target_displacement:.1f}%) ===")
        
        # Initialize baseline data for each error type
        if previous_frames is None:
            # First stage: all three start from original data
            baseline_data = {
                'topological': self.original_data.copy(),
                'statistical': self.original_data.copy(),
                'density': self.original_data.copy()
            }
            print(f"Starting from ORIGINAL data")
        else:
            # Subsequent stages: each uses its own previous best
            baseline_data = previous_frames.copy()
            if self.config.stage_increment is None:
                print(f"Building on previous stage (DIRECT JUMP mode)")
            else:
                print(f"Building on previous stage (applying +{self.config.stage_increment:.1f}% increment)")
        
        # Initialize best frames for each error type
        best_frames = {
            'topological': PerturbationFrame(stage_number, 0, 'topological', baseline_data['topological'].copy(), 
                                           ErrorMetrics(float('inf'), float('inf'), float('inf'))),
            'statistical': PerturbationFrame(stage_number, 0, 'statistical', baseline_data['statistical'].copy(),
                                           ErrorMetrics(float('inf'), float('inf'), float('inf'))),
            'density': PerturbationFrame(stage_number, 0, 'density', baseline_data['density'].copy(),
                                       ErrorMetrics(float('inf'), float('inf'), float('inf')))
        }
        
        # Storage for all errors from all three optimization paths
        all_errors = {
            'topological': [],
            'statistical': [],
            'density': []
        }
        
        # KEY CHANGE: Use stage_increment for perturbation, not target_displacement
        # In direct jump mode (stage_increment=None), use target_displacement directly
        if self.config.stage_increment is None:
            incremental_displacement = target_displacement
        else:
            incremental_displacement = self.config.stage_increment
        
        # NEW: Collect all candidate frames (for coverage-aware selection)
        all_candidates = {
            'topological': [],
            'statistical': [],
            'density': []
        }
        
        # Run optimization iterations for each error type independently
        print(f"Running {self.config.iterations_per_stage} iterations for each error type...")
        
        for error_type in ['topological', 'statistical', 'density']:
            print(f"  Optimizing for {error_type} error...")
            
            # Calculate properties for this error type's baseline data
            baseline_properties = self.data_loader.calculate_properties(baseline_data[error_type])
            
            for iteration in tqdm(range(self.config.iterations_per_stage), 
                                desc=f"  Stage {stage_number} - {error_type}", 
                                leave=False):
                # Apply INCREMENTAL perturbation from THIS error type's baseline
                # KEY: Apply stage_increment (e.g., 0.5%), not full target
                # Apply INCREMENTAL perturbation from THIS error type's baseline
                # KEY: Apply stage_increment (e.g., 0.5%), not full target
                # Use uniform random directions (no monotonic growth)
                perturbed_data = self.perturbation_engine.apply_perturbation(
                    baseline_data[error_type],
                    incremental_displacement, 
                    baseline_properties  # Use baseline-specific properties
                )
                
                # Calculate errors for this perturbed data
                errors = self.error_tracker.calculate_all_errors(perturbed_data)
                all_errors[error_type].append(errors)
                
                # Create candidate frame and add to collection
                candidate_frame = PerturbationFrame(
                    stage_number, iteration, error_type, perturbed_data.copy(), errors
                )
                all_candidates[error_type].append(candidate_frame)
        
        # NEW: Pareto front optimization (simple, no weighted scoring)
        print(f"\nSelecting best frames using Pareto optimization:")
        
        from pareto_selection import select_best_frames_pareto
        
        scale = min(self.data_properties.x_span, self.data_properties.y_span)
        best_frames = select_best_frames_pareto(
            all_candidates=all_candidates,
            original_data=self.original_data,
            scale=scale,
            verbose=True
        )
        
        # NEW: Adaptive refinement for underperforming points
        print(f"\nApplying adaptive refinement:")
        
        from adaptive_refinement import refine_all_paths
        
        refined_frames = refine_all_paths(
            best_frames=best_frames,
            original_data=self.original_data,
            target_displacement=target_displacement,
            scale=scale,
            error_tracker=self.error_tracker,
            threshold_factor=0.5,   # Refine points below 50% of target
            deficit_factor=0.5,     # Apply 50% of deficit
            error_tolerance=1.25,   # Allow 25% error increase
            max_attempts=5
        )
        
        # Use refined frames as best frames
        best_frames = refined_frames
        
        # Print stage summary
        print(f"\nStage {stage_number} completed (Target: {target_displacement:.1f}%):")
        for error_type in ['topological', 'statistical', 'density']:
            error_val = getattr(best_frames[error_type].error_metrics, f"{error_type}_error")
            
            # Calculate displacement stats for this path
            displacement_vectors = best_frames[error_type].data - self.original_data
            displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
            scale = min(self.data_properties.x_span, self.data_properties.y_span)
            displacement_percentages = (displacement_magnitudes / scale) * 100
            
            print(f"  {error_type.capitalize()}:")
            print(f"    Error: {error_val:.6f}")
            print(f"    Displacement - Min: {displacement_percentages.min():.2f}%, "
                  f"Mean: {displacement_percentages.mean():.2f}%, "
                  f"Max: {displacement_percentages.max():.2f}%")
        
        # Update the three separate current_data tracks for next stage
        self.current_data_topological = best_frames['topological'].data.copy()
        self.current_data_statistical = best_frames['statistical'].data.copy()
        self.current_data_density = best_frames['density'].data.copy()
        
        # Keep backward compatibility: update current_data with statistical best
        # self.current_data = best_frames['statistical'].data.copy()
        
        # Store all frames and data from this stage
        all_stage_frames = []
        for error_type in ['topological', 'statistical', 'density']:
            for errors in all_errors[error_type]:
                all_stage_frames.append(PerturbationFrame(
                    stage_number, len(all_stage_frames), error_type, 
                    best_frames[error_type].data.copy(), errors
                ))
        self.store_stage_data(stage_number, all_stage_frames)
        
        # NOTE: Saving is now handled in run_complete_analysis()
        # This allows control over when to save (final stage vs all stages)
        
        # Flatten all_errors for backward compatibility with StageResult
        all_errors_flat = []
        for error_type in ['topological', 'statistical', 'density']:
            all_errors_flat.extend(all_errors[error_type])
        
        return StageResult(stage_number, target_displacement, 
                          self.config.iterations_per_stage, best_frames, all_errors_flat)
    
    def run_direct_jump_benchmarks(self) -> None:
        """
        Run direct jump for each target to establish error benchmarks.
        
        This provides empirical error thresholds for the coverage objective:
        - Apply each target displacement directly from original (no increments)
        - Record the best error for each error type
        - Use these as maximum allowed errors (scaled by error_budget_factor)
        
        Example:
          Target: 20%
          Direct jump best topological error: 100 units
          Budget: 35% × 100 = 35 units max during incremental
        """
        if not self.config.enable_coverage_objective or not self.config.run_benchmark_first:
            print("Skipping direct jump benchmarks (coverage objective disabled or benchmark not requested)")
            return
        
        print("\n" + "=" * 70)
        print("RUNNING DIRECT JUMP BENCHMARKS")
        print("=" * 70)
        print(f"Purpose: Establish empirical error thresholds for coverage objective")
        print(f"Targets: {self.config.target_displacements}%")
        print(f"Iterations per target: {self.config.iterations_per_stage}")
        print()
        
        # Temporarily save error tracker baseline
        original_error_tracker_baseline = None
        if hasattr(self.error_tracker, '_baseline_data'):
            original_error_tracker_baseline = self.error_tracker._baseline_data
        
        # Set error tracker baseline to original data
        self.error_tracker.set_baseline(self.original_data)
        
        # Temporarily use 'uniform' direction for benchmarks (monotonic_growth doesn't make sense for direct jump)
        original_direction_method = self.perturbation_engine.direction_method
        self.perturbation_engine.direction_method = 'uniform'
        
        for target_displacement in self.config.target_displacements:
            print(f"\n--- Benchmark for {target_displacement}% ---")
            
            # Initialize best errors for this target
            best_errors = {
                'topological': float('inf'),
                'statistical': float('inf'),
                'density': float('inf')
            }
            
            # Run iterations
            print(f"Running {self.config.iterations_per_stage} iterations (direct jump)...")
            for iteration in tqdm(range(self.config.iterations_per_stage),
                                desc=f"  Benchmark {target_displacement}%",
                                leave=False):
                # Apply direct jump from original
                perturbed_data = self.perturbation_engine.apply_perturbation(
                    self.original_data,
                    target_displacement,
                    self.data_properties
                )
                
                # Calculate errors
                errors = self.error_tracker.calculate_all_errors(perturbed_data)
                
                # Update best for each error type
                if errors.topological_error < best_errors['topological']:
                    best_errors['topological'] = errors.topological_error
                if errors.statistical_error < best_errors['statistical']:
                    best_errors['statistical'] = errors.statistical_error
                if errors.density_error < best_errors['density']:
                    best_errors['density'] = errors.density_error
            
            # Store benchmarks
            self.direct_jump_benchmarks[target_displacement] = best_errors
            
            # Print benchmark results
            print(f"  Benchmark errors (best from {self.config.iterations_per_stage} iterations):")
            print(f"    Topological: {best_errors['topological']:.6f}")
            print(f"    Statistical: {best_errors['statistical']:.6f}")
            print(f"    Density:     {best_errors['density']:.6f}")
            
            # Calculate and print allowed budgets
            print(f"  Allowed budget ({self.config.error_budget_factor * 100:.0f}% of benchmark):")
            print(f"    Topological: {best_errors['topological'] * self.config.error_budget_factor:.6f}")
            print(f"    Statistical: {best_errors['statistical'] * self.config.error_budget_factor:.6f}")
            print(f"    Density:     {best_errors['density'] * self.config.error_budget_factor:.6f}")
        
        # Restore original direction method
        self.perturbation_engine.direction_method = original_direction_method
        
        print("\n[DONE] Direct jump benchmarks complete")
        print(f"  Benchmarks for {len(self.direct_jump_benchmarks)} targets stored")
        print("=" * 70)
    
    def run_complete_analysis(self) -> None:
        """
        Run the complete multi-stage perturbation analysis with incremental displacements.
        
        NEW STRATEGY:
        - For each target displacement (1%, 2.5%, 5%, etc.):
          - Build up in stage_increment steps (default 0.5%)
          - Each stage applies +0.5% from previous stage's best frame
          - Three independent evolutionary paths (topological, statistical, density)
        
        Example for 2.5% target:
          Stage 1: ORIG → +0.5% → FRAME_0.5%
          Stage 2: FRAME_0.5% → +0.5% → FRAME_1.0%
          Stage 3: FRAME_1.0% → +0.5% → FRAME_1.5%
          Stage 4: FRAME_1.5% → +0.5% → FRAME_2.0%
          Stage 5: FRAME_2.0% → +0.5% → FRAME_2.5% (final, saved)
        """                     
        print("=" * 70)
        if self.config.stage_increment is None:
            print("STARTING DIRECT JUMP TDA PRIVACY ANALYSIS")
        else:
            print("STARTING INCREMENTAL TDA PRIVACY ANALYSIS WITH PARETO OPTIMIZATION")
        print("=" * 70)
        
        print(f"Configuration:")
        print(f"  Target displacements: {self.config.target_displacements}%")
        if self.config.stage_increment is None:
            print(f"  Mode: DIRECT JUMP (single stage per target)")
        else:
            print(f"  Stage increment: {self.config.stage_increment}%")
        print(f"  Iterations per stage: {self.config.iterations_per_stage}")
        print(f"  k-neighbors: {self.config.k_neighbors}")
        print(f"  Direction method: {self.config.direction_method}")
        print(f"  Save all stages: {self.config.save_all_stages}")
        print(f"  Optimization: Pareto front + adaptive refinement")
        print(f"  Three independent optimization paths: topological, statistical, density")
        print()
        
        # Loop through each target displacement
        for target_idx, target_displacement in enumerate(self.config.target_displacements):
            print("\n" + "=" * 70)
            print(f"TARGET DISPLACEMENT: {target_displacement}%")
            print("=" * 70)
            
            # Get stage sequence for this target
            stage_sequence = self.config.get_stage_sequence(target_displacement)
            num_stages = len(stage_sequence)
            
            if self.config.stage_increment is None:
                print(f"Stages: {num_stages} (DIRECT JUMP) = {stage_sequence}")
            else:
                print(f"Stages: {num_stages} × {self.config.stage_increment}% = {stage_sequence}")
            print(f"Total iterations: {num_stages} × {self.config.iterations_per_stage} = {num_stages * self.config.iterations_per_stage}")
            print()
            
            # Initialize previous_frames for this target (start from original)
            previous_frames = None
            
            # Loop through each incremental stage for this target
            for stage_idx, current_stage_displacement in enumerate(stage_sequence, start=1):
                # Run stage optimization
                stage_result = self.run_stage_optimization(
                    stage_number=stage_idx,
                    target_displacement=current_stage_displacement,
                    previous_frames=previous_frames
                )
                
                # Store results
                self.stage_results.append(stage_result)
                
                # Update previous_frames: each error type's best becomes baseline for next stage
                previous_frames = {
                    'topological': stage_result.best_frames['topological'].data.copy(),
                    'statistical': stage_result.best_frames['statistical'].data.copy(),
                    'density': stage_result.best_frames['density'].data.copy()
                }
                
                # Store best frames for tracking (but don't save CSV yet)
                is_final_stage = (stage_idx == num_stages)
                
                # Store frame keys for ALL stages (for summary export)
                for error_type in ['topological', 'statistical', 'density']:
                    frame_key = f"stage_{current_stage_displacement}_{error_type}"
                    self.best_frames[frame_key] = stage_result.best_frames[error_type]
                
                # Only save CSV files for FINAL stage (not intermediate)
                if is_final_stage:
                    self._save_displacement_data(
                        stage_number=stage_idx,
                        target_displacement=target_displacement,
                        current_stage_displacement=current_stage_displacement,
                        best_frames=stage_result.best_frames,
                        is_final_stage=True
                    )
                
                # Calculate and display cumulative displacement from original
                if is_final_stage:
                    print(f"\n  Calculating actual displacement from original data:")
                    for error_type in ['topological', 'statistical', 'density']:
                        displacement_stats = self.perturbation_engine.calculate_displacement_statistics(
                            self.original_data,
                            stage_result.best_frames[error_type].data
                        )
                        print(f"    {error_type.capitalize()}: Mean={displacement_stats['mean_displacement']:.4f}, "
                              f"Max={displacement_stats['max_displacement']:.4f}")
            
            print(f"\n✓ Completed target {target_displacement}% ({num_stages} stages)")
        
        print(f"\n" + "=" * 70)
        print("ANALYSIS COMPLETE")
        total_targets = len(self.config.target_displacements)
        total_stages = sum(len(self.config.get_stage_sequence(t)) for t in self.config.target_displacements)
        print(f"Processed {total_targets} targets with {total_stages} total stages")
        print(f"Results saved to: {self.config.output_dir}")
        
        # Export analysis summary for manual review
        self.export_analysis_summary()
        
        # Show final summary
        self._print_final_summary()
    
    def export_analysis_summary(self) -> None:
        """
        Export comprehensive analysis summary CSV for manual error analysis.
        
        Creates a CSV with displacement and error statistics for EVERY STAGE:
        - Dataset
        - Stage displacement (0.5%, 1.0%, 1.5%, 2.0%, 2.5%, etc.)
        - Error type (topological, statistical, density)
        
        This allows tracking progression through all incremental stages.
        """
        import pandas as pd
        
        print(f"\nExporting analysis summary for all stages...")
        
        summary_data = []
        scale = min(self.data_properties.x_span, self.data_properties.y_span)
        
        # Extract dataset name
        if self.dataset_filename:
            dataset_name = os.path.splitext(os.path.basename(self.dataset_filename))[0]
        else:
            dataset_name = "dataset"
        
        # Collect data for EVERY stage (not just final targets)
        for frame_key, frame in self.best_frames.items():
            # Extract stage displacement from key (format: "stage_1.5_topological")
            if frame_key.startswith("stage_"):
                parts = frame_key.split("_")
                stage_displacement = float(parts[1])
                error_type = parts[2]
                
                # Calculate displacement statistics
                displacement_vectors = frame.data - self.original_data
                displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
                displacement_percentages = (displacement_magnitudes / scale) * 100
                
                # Calculate coverage at different thresholds
                threshold_50 = stage_displacement * 0.5
                threshold_75 = stage_displacement * 0.75
                coverage_50 = np.mean(displacement_percentages >= threshold_50) * 100
                coverage_75 = np.mean(displacement_percentages >= threshold_75) * 100
                
                # Get error
                error = getattr(frame.error_metrics, f"{error_type}_error")
                
                # Store row
                summary_data.append({
                    'Dataset': dataset_name,
                    'Stage_%': f"{stage_displacement:.1f}",
                    'ErrorType': error_type,
                    'MinDisp_%': f"{displacement_percentages.min():.2f}",
                    'MeanDisp_%': f"{displacement_percentages.mean():.2f}",
                    'MedianDisp_%': f"{np.median(displacement_percentages):.2f}",
                    'MaxDisp_%': f"{displacement_percentages.max():.2f}",
                    'StdDisp_%': f"{displacement_percentages.std():.2f}",
                    'Coverage_50%': f"{coverage_50:.1f}",
                    'Coverage_75%': f"{coverage_75:.1f}",
                    'Error': f"{error:.6f}"
                })
        
        # Sort by stage displacement then error type for easier reading
        df = pd.DataFrame(summary_data)
        df = df.sort_values(['Stage_%', 'ErrorType'])
        
        summary_path = f"{self.config.output_dir}/ANALYSIS_SUMMARY.csv"
        df.to_csv(summary_path, index=False)
        
        print(f"✓ Analysis summary exported to: {summary_path}")
        print(f"  Includes {len(summary_data)} rows (all stages × 3 error types)")
        print(f"  Review this file to track progression and determine acceptable error thresholds")
    
    def _print_final_summary(self) -> None:
        """Print final analysis summary."""
        if not self.stage_results:
            return
        
        print("\nFinal Summary:")
        print("-" * 40)
        
        final_stage = self.stage_results[-1]
        for error_type in ['topological', 'statistical', 'density']:
            frame = final_stage.best_frames[error_type]
            error_val = getattr(frame.error_metrics, f"{error_type}_error")
            print(f"Final {error_type} error: {error_val:.6f}")
        
        # Calculate total displacement achieved
        final_data = final_stage.best_frames['statistical'].data
        displacement_stats = self.perturbation_engine.calculate_displacement_statistics(
            self.original_data, final_data
        )
        print(f"\nDisplacement Statistics:")
        print(f"  Mean displacement: {displacement_stats['mean_displacement']:.4f}")
        print(f"  Max displacement: {displacement_stats['max_displacement']:.4f}")
        print(f"  Total displacement: {displacement_stats['total_displacement']:.4f}")
    
    def run_complete_analysis_topological_only(self) -> bool:
        """
        Run analysis with ONLY topological optimization using TRUE distances.
        
        Uses actual GUDHI bottleneck and Wasserstein distances:
        - Bottleneck H0, Bottleneck H1
        - Wasserstein H0, Wasserstein H1 (order=1)
        - Combined: Average of all four
        
        Skips statistical and density optimization entirely.
        
        Returns:
            True if successful, False otherwise
        """
        print("=" * 70)
        print("TDA PRIVACY ANALYSIS - TOPOLOGICAL ONLY (TRUE DISTANCES)")
        print("=" * 70)
        
        print(f"Configuration:")
        print(f"  Target displacements: {self.config.target_displacements}%")
        print(f"  Stage increment: {self.config.stage_increment}%")
        print(f"  Iterations per stage: {self.config.iterations_per_stage}")
        print(f"  Mode: TOPOLOGICAL ONLY")
        print(f"  Distances: Bottleneck H0/H1 + Wasserstein H0/H1 (averaged)")
        print()
        
        # Loop through each target displacement
        for target_idx, target_displacement in enumerate(self.config.target_displacements):
            print("\n" + "=" * 70)
            print(f"TARGET DISPLACEMENT: {target_displacement}%")
            print("=" * 70)
            
            # Get stage sequence for this target
            stage_sequence = self.config.get_stage_sequence(target_displacement)
            num_stages = len(stage_sequence)
            
            print(f"Stages: {num_stages} × {self.config.stage_increment}% = {stage_sequence}")
            print(f"Total iterations: {num_stages} × {self.config.iterations_per_stage} = {num_stages * self.config.iterations_per_stage}")
            print()
            
            # Initialize baseline for topological path only
            current_topological_data = self.original_data.copy()
            
            # Loop through each incremental stage
            for stage_idx, current_stage_displacement in enumerate(stage_sequence, start=1):
                print(f"\nStage {stage_idx}/{num_stages}: {current_stage_displacement}%")
                print("-" * 70)
                
                # Run topological optimization ONLY
                best_frame = self._run_single_path_optimization(
                    stage_number=stage_idx,
                    target_displacement=current_stage_displacement,
                    baseline_data=current_topological_data,
                    error_type='topological'
                )
                
                # Update baseline for next stage
                current_topological_data = best_frame.data.copy()
                
                # Save if final stage
                is_final_stage = (stage_idx == num_stages)
                if is_final_stage:
                    self._save_topological_only_data(
                        target_displacement=target_displacement,
                        best_frame=best_frame
                    )
        
        print(f"\n" + "=" * 70)
        print("TOPOLOGICAL-ONLY ANALYSIS COMPLETE")
        print("=" * 70)
        print(f"Results saved to: {self.config.output_dir}/")
        
        return True
    
    def _run_single_path_optimization(
        self,
        stage_number: int,
        target_displacement: float,
        baseline_data: np.ndarray,
        error_type: str
    ):
        """
        Run optimization for a single error type path.
        
        Args:
            stage_number: Current stage number
            target_displacement: Target displacement for this stage
            baseline_data: Baseline data to perturb from
            error_type: Type of error ('topological', 'statistical', or 'density')
        
        Returns:
            Best PerturbationFrame after Pareto + Refinement
        """
        from tda_privacy.core import PerturbationFrame
        from pareto_selection import select_best_frames_pareto
        from adaptive_refinement import refine_all_paths
        
        # Calculate incremental displacement
        if self.config.stage_increment is None:
            incremental_displacement = target_displacement
        else:
            incremental_displacement = self.config.stage_increment
        
        # Calculate baseline properties
        baseline_properties = self.data_loader.calculate_properties(baseline_data)
        
        # Collect candidate frames
        all_candidates = []
        
        print(f"  Optimizing for {error_type} error...")
        print(f"  Generating {self.config.iterations_per_stage} candidates...")
        
        for iteration in range(self.config.iterations_per_stage):
            # Apply incremental perturbation
            perturbed_data = self.perturbation_engine.apply_perturbation(
                baseline_data,
                incremental_displacement,
                baseline_properties
            )
            
            # Calculate errors
            errors = self.error_tracker.calculate_all_errors(perturbed_data)
            
            # Create candidate frame
            candidate_frame = PerturbationFrame(
                stage_number, iteration, error_type, perturbed_data.copy(), errors
            )
            all_candidates.append(candidate_frame)
            
            if (iteration + 1) % 20 == 0:
                print(f"    Progress: {iteration + 1}/{self.config.iterations_per_stage}")
        
        # Pareto front optimization
        print(f"  Pareto optimization...")
        scale = min(self.data_properties.x_span, self.data_properties.y_span)
        
        best_frames_dict = select_best_frames_pareto(
            all_candidates={error_type: all_candidates},
            original_data=self.original_data,
            scale=scale,
            verbose=False
        )
        
        best_frame = best_frames_dict[error_type]
        
        # Adaptive refinement
        print(f"  Adaptive refinement...")
        refined_frames_dict = refine_all_paths(
            best_frames={error_type: best_frame},
            original_data=self.original_data,
            target_displacement=target_displacement,
            scale=scale,
            error_tracker=self.error_tracker,
            threshold_factor=0.5,
            deficit_factor=0.5,
            error_tolerance=1.25,
            max_attempts=5
        )
        
        refined_frame = refined_frames_dict[error_type]
        
        # Print results
        error_val = getattr(refined_frame.error_metrics, f"{error_type}_error")
        displacement_vectors = refined_frame.data - self.original_data
        displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
        displacement_percentages = (displacement_magnitudes / scale) * 100
        
        print(f"  {error_type.capitalize()} Results:")
        print(f"    Error: {error_val:.6f}")
        print(f"    Displacement - Min: {displacement_percentages.min():.2f}%, "
              f"Mean: {displacement_percentages.mean():.2f}%, "
              f"Max: {displacement_percentages.max():.2f}%")
        
        # If topological, also print individual distance components
        if error_type == 'topological' and hasattr(self.error_tracker.topological_calculator, 'last_individual_distances'):
            ind_dist = self.error_tracker.topological_calculator.last_individual_distances
            if ind_dist:
                print(f"    Individual Distances:")
                print(f"      Bottleneck H0: {ind_dist.get('bottleneck_h0', 0):.6f}")
                print(f"      Bottleneck H1: {ind_dist.get('bottleneck_h1', 0):.6f}")
                print(f"      Wasserstein H0: {ind_dist.get('wasserstein_h0', 0):.6f}")
                print(f"      Wasserstein H1: {ind_dist.get('wasserstein_h1', 0):.6f}")
        
        return refined_frame
    
    def _save_topological_only_data(
        self,
        target_displacement: float,
        best_frame
    ) -> None:
        """
        Save topological-only results.
        
        Args:
            target_displacement: Target displacement percentage
            best_frame: Best frame from topological optimization
        """
        import pandas as pd
        
        # Create output directory
        displacement_dir = f"{self.config.output_dir}/displacement_{target_displacement:.1f}%"
        os.makedirs(displacement_dir, exist_ok=True)
        
        # Save topological data
        topological_file = os.path.join(displacement_dir, "topological.csv")
        topological_df = pd.DataFrame(best_frame.data, columns=['x', 'y'])
        topological_df.to_csv(topological_file, index=False)
        
        print(f"\n  ✓ Saved: {topological_file}")
        
        # Calculate and print error details
        error_val = getattr(best_frame.error_metrics, 'topological_error')
        scale = min(self.data_properties.x_span, self.data_properties.y_span)
        displacement_vectors = best_frame.data - self.original_data
        displacement_magnitudes = np.linalg.norm(displacement_vectors, axis=1)
        displacement_percentages = (displacement_magnitudes / scale) * 100
        
        print(f"  Topological Error: {error_val:.6f}")
        print(f"  Mean Displacement: {displacement_percentages.mean():.2f}%")
        print(f"  Displacement Range: [{displacement_percentages.min():.2f}%, {displacement_percentages.max():.2f}%]")
        
        # Print individual distances if available
        if hasattr(self.error_tracker.topological_calculator, 'last_individual_distances'):
            ind_dist = self.error_tracker.topological_calculator.last_individual_distances
            if ind_dist:
                print(f"  Individual Distances:")
                print(f"    Bottleneck H0: {ind_dist.get('bottleneck_h0', 0):.6f}")
                print(f"    Bottleneck H1: {ind_dist.get('bottleneck_h1', 0):.6f}")
                print(f"    Wasserstein H0: {ind_dist.get('wasserstein_h0', 0):.6f}")
                print(f"    Wasserstein H1: {ind_dist.get('wasserstein_h1', 0):.6f}")
    
    def visualize_results(self, show_progression: bool = True) -> None:
        """
        Visualize analysis results.
        
        Args:
            show_progression: Whether to show error progression plots
        """
        if not self.stage_results:
            print("No results to visualize. Run analysis first.")
            return
        
        print("Generating visualizations...")
        
        # Show original vs final comparison
        final_frame = self.best_frames[f"stage_{len(self.stage_results)}_statistical"]
        self.plotter.plot_data_comparison(
            self.original_data,
            final_frame.data,
            "Original vs Final Perturbed Data"
        )
        
        # Show error progression if requested
        if show_progression and len(self.stage_results) > 1:
            # Collect errors from each stage's best statistical frame
            stage_errors = []
            for stage_result in self.stage_results:
                stage_errors.append(stage_result.best_frames['statistical'].error_metrics)
            
            self.plotter.plot_error_progression(
                stage_errors, 
                "Error Progression Across Stages"
            )
    
    def store_stage_data(self, stage_number: int, stage_frames: List[PerturbationFrame]) -> None:
        """
        Store all data and frames from a completed stage.
        
        Args:
            stage_number: The stage number
            stage_frames: All frames generated in this stage
        """
        # Store the best statistical frame's data for this stage
        best_statistical = min(stage_frames, key=lambda f: f.error_metrics.statistical_error)
        self.all_stage_data.append(best_statistical.data.copy())
        
        # Store all frames from this stage
        self.all_frames.append(stage_frames.copy())
        
        # Calculate displacement statistics for this stage
        if len(self.all_stage_data) > 1:
            prev_data = self.all_stage_data[-2] if len(self.all_stage_data) > 1 else self.original_data
            current_data = self.all_stage_data[-1]
            
            displacements = np.sqrt(np.sum((current_data - prev_data) ** 2, axis=1))
            
            displacement_stats = {
                'stage': stage_number,
                'mean_displacement': float(np.mean(displacements)),
                'max_displacement': float(np.max(displacements)),
                'min_displacement': float(np.min(displacements)),
                'total_displacement': float(np.sum(displacements)),
                'displacement_std': float(np.std(displacements))
            }
        else:
            # First stage - compare with original
            displacements = np.sqrt(np.sum((self.all_stage_data[0] - self.original_data) ** 2, axis=1))
            
            displacement_stats = {
                'stage': stage_number,
                'mean_displacement': float(np.mean(displacements)),
                'max_displacement': float(np.max(displacements)),
                'min_displacement': float(np.min(displacements)),
                'total_displacement': float(np.sum(displacements)),
                'displacement_std': float(np.std(displacements))
            }
        
        self.displacement_history.append(displacement_stats)
        
        # Store error progression
        self.error_progression.append(best_statistical.error_metrics)
    
    def get_stage_summary(self) -> Dict[str, any]:
        """
        Get a comprehensive summary of all stages.
        
        Returns:
            Dictionary containing complete stage analysis
        """
        return {
            'total_stages': len(self.all_stage_data),
            'stage_data': self.all_stage_data,
            'displacement_history': self.displacement_history,
            'error_progression': self.error_progression,
            'original_data': self.original_data,
            'final_data': self.all_stage_data[-1] if self.all_stage_data else None,
            'total_frames_generated': sum(len(frames) for frames in self.all_frames),
            'config': self.config
        }
    
    def get_comprehensive_displacement_stats(self) -> Dict[str, any]:
        """
        Get comprehensive displacement statistics across all stages.
        
        Returns:
            Dictionary with detailed displacement analysis
        """
        if not self.all_stage_data:
            return {}
        
        # Calculate cumulative displacement from original
        final_data = self.all_stage_data[-1]
        total_displacements = np.sqrt(np.sum((final_data - self.original_data) ** 2, axis=1))
        
        return {
            'per_stage_stats': self.displacement_history,
            'cumulative_displacement': {
                'mean': float(np.mean(total_displacements)),
                'max': float(np.max(total_displacements)),
                'min': float(np.min(total_displacements)),
                'total': float(np.sum(total_displacements)),
                'std': float(np.std(total_displacements))
            },
            'displacement_target_achieved': float(np.mean(total_displacements)) >= self.config.total_displacement,
            'total_stages': len(self.all_stage_data)
        }
    
    def visualize_complete_analysis(self) -> None:
        """
        Create comprehensive visualizations showing all stages and analysis.
        """
        if not self.all_stage_data:
            print("No stage data available for visualization.")
            return
        
        # Show displacement per stage with different colors
        stage_names = [f"Stage {i+1}" for i in range(len(self.all_stage_data))]
        self.plotter.plot_displacement_per_stage(
            self.original_data,
            self.all_stage_data,
            stage_names,
            "Point Displacement Across All Stages"
        )
        
        # Show comprehensive analysis
        stage_results_for_viz = []
        for i, data in enumerate(self.all_stage_data):
            stage_results_for_viz.append({
                'data': data,
                'topological_error': self.error_progression[i].topological_error,
                'statistical_error': self.error_progression[i].statistical_error
            })
        
        self.plotter.plot_comprehensive_analysis(
            self.original_data,
            stage_results_for_viz,
            self.all_stage_data[-1],
            "Complete TDA Privacy Analysis"
        )
        
        # Display displacement statistics
        displacement_stats = self.get_comprehensive_displacement_stats()
        self.plotter.plot_displacement_statistics(
            displacement_stats,
            "Comprehensive Displacement Statistics"
        )
        
        # Display topological distance statistics
        if self.original_analysis and self.final_analysis:
            original_diagram = self.topology_analyzer.compute_persistent_diagram(self.original_data)
            final_diagram = self.topology_analyzer.compute_persistent_diagram(self.all_stage_data[-1])
            bottleneck_dist = self.topology_analyzer.calculate_bottleneck_distance(
                original_diagram, final_diagram
            )
            
            self.plotter.display_topological_distance_statistics(
                original_diagram,
                final_diagram,
                bottleneck_dist,
                "Topological Distance Analysis"
            )
    
    def create_comprehensive_comparison(self, title: str = "Comprehensive TDA Privacy Analysis") -> None:
        """
        Create a comprehensive comparison visualization showing original vs perturbed data
        with all statistics, persistence diagrams, density maps, and displacement analysis.
        
        Args:
            title: Title for the visualization
        """
        if not self.all_stage_data:
            print("No perturbed data available for comparison.")
            return
        
        # Get original analysis
        original_stats = self.stats_analyzer.compute_statistical_properties(self.original_data)
        original_diagram = self.topology_analyzer.compute_persistent_diagram(self.original_data)
        original_density = self.density_analyzer.compute_density_map(self.original_data)
        
        # Get final perturbed analysis
        final_data = self.all_stage_data[-1]
        final_stats = self.stats_analyzer.compute_statistical_properties(final_data)
        final_diagram = self.topology_analyzer.compute_persistent_diagram(final_data)
        final_density = self.density_analyzer.compute_density_map(final_data)
        
        # Create comprehensive comparison
        self.plotter.plot_comprehensive_comparison(
            original_data=self.original_data,
            perturbed_data=final_data,
            original_stats=original_stats,
            perturbed_stats=final_stats,
            original_diagram=original_diagram,
            perturbed_diagram=final_diagram,
            original_density=original_density,
            perturbed_density=final_density,
            title=title,
            dataset_filename=self.dataset_filename
        )
    
    def _save_displacement_data(
        self, 
        stage_number: int, 
        target_displacement: float,
        current_stage_displacement: float,
        best_frames: Dict[str, PerturbationFrame],
        is_final_stage: bool = False
    ) -> None:
        """
        Save data CSV files for FINAL stage only.
        
        (Intermediate stages are tracked in memory for ANALYSIS_SUMMARY.csv,
         but their datapoints are not saved to disk)
        
        Args:
            stage_number: Current stage number
            target_displacement: Target displacement for this analysis run
            current_stage_displacement: Current cumulative displacement for this stage
            best_frames: Dict containing best frames for each error type
                        Keys: 'topological', 'statistical', 'density'
            is_final_stage: Whether this is the final stage for the target
        """
        import pandas as pd
        
        # Only save CSV files for final stage
        if not is_final_stage:
            return
        
        # Create folder for the final target displacement
        displacement_dir = f"{self.config.output_dir}/displacement_{target_displacement:.1f}%"
        os.makedirs(displacement_dir, exist_ok=True)
        
        # Extract dataset name from filename
        if self.dataset_filename:
            dataset_name = os.path.splitext(os.path.basename(self.dataset_filename))[0]
        else:
            dataset_name = "dataset"
        
        # Save CSV for each error type
        for error_type in ['topological', 'statistical', 'density']:
            data = best_frames[error_type].data
            
            # Save as CSV
            df = pd.DataFrame(data, columns=['x', 'y'])
            csv_path = f"{displacement_dir}/{dataset_name}_{target_displacement:.1f}%_{error_type}.csv"
            df.to_csv(csv_path, index=False)
            
            print(f"  [SAVED] {target_displacement:.1f}% {error_type}: {csv_path}")
            
            # Create visualization if enabled
            if self.config.save_visualizations:
                try:
                    self._create_displacement_visualization(
                        target_displacement, data, displacement_dir, dataset_name, error_type
                    )
                except Exception as viz_error:
                    print(f"    Warning: {error_type} visualization failed: {viz_error}")
    
    def _create_displacement_visualization(self, displacement_percent: float, data: np.ndarray, 
                                        output_dir: str, dataset_name: str, error_type: str) -> None:
        """
        Create comprehensive visualization for a specific displacement percentage and error type.
        
        Args:
            displacement_percent: Displacement percentage
            data: Perturbed data
            output_dir: Output directory for this displacement
            dataset_name: Name of the dataset
            error_type: Type of error optimization ('topological', 'statistical', 'density')
        """
        try:
            # Create comprehensive analysis plot
            title = f"TDA Privacy Analysis: {dataset_name} - {displacement_percent:.1f}% Displacement ({error_type.capitalize()})"
            
            # Analyze the displaced data
            stats = self.stats_analyzer.compute_statistical_properties(data)
            diagram = self.topology_analyzer.compute_persistent_diagram(data)
            density = self.density_analyzer.compute_density_map(data)
            
            # Original analysis
            original_stats = self.stats_analyzer.compute_statistical_properties(self.original_data)
            original_diagram = self.topology_analyzer.compute_persistent_diagram(self.original_data)
            original_density = self.density_analyzer.compute_density_map(self.original_data)
            
            # Create a custom comprehensive comparison for this displacement
            self._create_custom_comprehensive_plot(
                original_data=self.original_data,
                perturbed_data=data,
                original_stats=original_stats,
                perturbed_stats=stats,
                original_diagram=original_diagram,
                perturbed_diagram=diagram,
                original_density=original_density,
                perturbed_density=density,
                title=title,
                output_path=f"{output_dir}/{dataset_name}_{displacement_percent:.1f}%_{error_type}_comprehensive.png"
            )
            
            print(f"    Created {error_type} visualization: {dataset_name}_{displacement_percent:.1f}%_{error_type}_comprehensive.png")
            
        except Exception as e:
            print(f"    Warning: Could not create {error_type} visualization for {displacement_percent:.1f}%: {e}")
    
    def run_sequential_analysis_for_all_datasets(self, data_dir: str = "data") -> Dict[str, bool]:
        """
        Run incremental displacement analysis for all datasets in the data directory.
        
        Args:
            data_dir: Directory containing CSV datasets
            
        Returns:
            Dictionary mapping dataset names to success status
        """
        if not os.path.exists(data_dir):
            print(f"Data directory '{data_dir}' not found!")
            return {}
        
        csv_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]
        
        if not csv_files:
            print(f"No CSV files found in '{data_dir}' directory!")
            return {}
        
        results = {}
        
        print(f"Processing {len(csv_files)} datasets with incremental displacement strategy")
        print(f"Targets: {self.config.target_displacements}% | Increment: {self.config.stage_increment}%")
        print("=" * 80)
        
        for i, csv_file in enumerate(csv_files, 1):
            dataset_path = os.path.join(data_dir, csv_file)
            dataset_name = os.path.splitext(csv_file)[0]
            
            print(f"\n[{i}/{len(csv_files)}] Processing: {csv_file}")
            print("-" * 60)
            
            try:
                # Reset analyzer for new dataset
                self._reset_for_new_dataset()
                
                # Load and analyze the dataset
                if self.load_and_initialize(dataset_path):
                    # Run the complete sequential analysis
                    self.run_complete_analysis()
                    
                    # Create summary visualization for this dataset
                    self._create_dataset_summary(dataset_name)
                    
                    results[dataset_name] = True
                    print(f"✅ Successfully processed {csv_file}")
                else:
                    results[dataset_name] = False
                    print(f"❌ Failed to load {csv_file}")
                    
            except Exception as e:
                results[dataset_name] = False
                print(f"❌ Error processing {csv_file}: {str(e)}")
        
        return results
    
    def _reset_for_new_dataset(self) -> None:
        """Reset analyzer state for processing a new dataset."""
        self.original_data = None
        self.current_data = None
        self.current_data_topological = None
        self.current_data_statistical = None
        self.current_data_density = None
        self.data_properties = None
        self.stage_results = []
        self.best_frames = {}
        self.all_stage_data = []
        self.all_frames = []
        self.displacement_history = []
        self.error_progression = []
        self.original_analysis = None
        self.final_analysis = None
        self.dataset_filename = None
    
    def _create_dataset_summary(self, dataset_name: str) -> None:
        """
        Create a summary visualization showing all displacement stages for a dataset.
        
        Args:
            dataset_name: Name of the dataset
        """
        # Skip summary visualizations for now to focus on CSV data generation
        print(f"  Dataset {dataset_name} processing completed - CSV files saved")
    
    def _create_simple_comparison_plot(self, original_data: np.ndarray, perturbed_data: np.ndarray, 
                                     title: str, output_path: str) -> None:
        """
        Create a simple comparison plot for individual displacement stages.
        
        Args:
            original_data: Original dataset
            perturbed_data: Perturbed dataset 
            title: Plot title
            output_path: Output file path
        """
        import matplotlib.pyplot as plt
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        # Plot 1: Original data
        axes[0].scatter(original_data[:, 0], original_data[:, 1], alpha=0.6, s=20, c='blue')
        axes[0].set_title('Original Data')
        axes[0].set_xlabel('X')
        axes[0].set_ylabel('Y') 
        axes[0].grid(True, alpha=0.3)
        
        # Plot 2: Perturbed data
        axes[1].scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.6, s=20, c='red')
        axes[1].set_title('Perturbed Data')
        axes[1].set_xlabel('X')
        axes[1].set_ylabel('Y')
        axes[1].grid(True, alpha=0.3)
        
        # Plot 3: Displacement visualization
        for i in range(len(original_data)):
            axes[2].plot([original_data[i, 0], perturbed_data[i, 0]], 
                        [original_data[i, 1], perturbed_data[i, 1]], 
                        'gray', alpha=0.3, linewidth=0.5)
        
        axes[2].scatter(original_data[:, 0], original_data[:, 1], alpha=0.6, s=20, c='blue', label='Original')
        axes[2].scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.6, s=20, c='red', label='Perturbed')
        axes[2].set_title('Displacement Vectors')
        axes[2].set_xlabel('X')
        axes[2].set_ylabel('Y')
        axes[2].legend()
        axes[2].grid(True, alpha=0.3)
        
        plt.suptitle(title, fontsize=16)
        plt.tight_layout()
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save the plot
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"    Saved visualization: {output_path}")
    
    def _create_custom_comprehensive_plot(self, original_data: np.ndarray, perturbed_data: np.ndarray,
                                        original_stats: any, perturbed_stats: any,
                                        original_diagram: any, perturbed_diagram: any,
                                        original_density: np.ndarray, perturbed_density: np.ndarray,
                                        title: str, output_path: str) -> None:
        """
        Create a comprehensive analysis plot similar to the original plotter but with custom output path.
        
        Args:
            original_data: Original dataset
            perturbed_data: Perturbed dataset
            original_stats: Original statistical properties
            perturbed_stats: Perturbed statistical properties
            original_diagram: Original persistence diagram
            perturbed_diagram: Perturbed persistence diagram
            original_density: Original density map
            perturbed_density: Perturbed density map
            title: Plot title
            output_path: Output file path
        """
        import matplotlib.pyplot as plt
        import numpy as np
        import gc  # For garbage collection
        
        # Clear any existing plots
        plt.clf()
        plt.close('all')
        
        # Create figure with subplots (3 rows, 3 columns)
        fig = plt.figure(figsize=(18, 14))  # Slightly smaller for memory efficiency
        
        # Row 1: Original Data Analysis
        # Original scatter plot
        ax1 = plt.subplot(3, 3, 1)
        ax1.scatter(original_data[:, 0], original_data[:, 1], alpha=0.7, s=30, c='blue')
        ax1.set_title('Original Data')
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.grid(True, alpha=0.3)
        
        # Add statistics text
        stats_text = f"Mean: ({original_stats.x_mean:.2f}, {original_stats.y_mean:.2f})\n"
        stats_text += f"Std: ({original_stats.x_std:.2f}, {original_stats.y_std:.2f})\n"
        stats_text += f"Corr: {original_stats.correlation:.4f}"
        ax1.text(0.02, 0.98, stats_text, transform=ax1.transAxes, fontsize=8,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Original persistence diagram
        ax2 = plt.subplot(3, 3, 2)
        if hasattr(original_diagram, 'h0') and len(original_diagram.h0) > 0:
            ax2.scatter(original_diagram.h0[:, 0], original_diagram.h0[:, 1], 
                       c='red', s=30, alpha=0.7, label='H0 (CC)')
        if hasattr(original_diagram, 'h1') and len(original_diagram.h1) > 0:
            ax2.scatter(original_diagram.h1[:, 0], original_diagram.h1[:, 1], 
                       c='green', s=30, alpha=0.7, label='H1 (Loops)')
        
        # Diagonal line
        max_val = max(ax2.get_xlim()[1], ax2.get_ylim()[1]) if ax2.get_xlim()[1] > 0 else 10
        ax2.plot([0, max_val], [0, max_val], 'k--', alpha=0.5)
        ax2.set_title('Original Persistence Diagram')
        ax2.set_xlabel('Birth')
        ax2.set_ylabel('Death')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Original density map
        ax3 = plt.subplot(3, 3, 3)
        im1 = ax3.imshow(original_density, cmap='Blues', origin='lower', aspect='auto')
        ax3.set_title('Original Density Map')
        ax3.set_xlabel('X Grid')
        ax3.set_ylabel('Y Grid')
        plt.colorbar(im1, ax=ax3, fraction=0.046, pad=0.04)
        
        # Row 2: Perturbed Data Analysis
        # Perturbed scatter plot
        ax4 = plt.subplot(3, 3, 4)
        ax4.scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.7, s=30, c='red')
        ax4.set_title('Perturbed Data')
        ax4.set_xlabel('X')
        ax4.set_ylabel('Y')
        ax4.grid(True, alpha=0.3)
        
        # Add perturbed statistics text
        perturbed_stats_text = f"Mean: ({perturbed_stats.x_mean:.2f}, {perturbed_stats.y_mean:.2f})\n"
        perturbed_stats_text += f"Std: ({perturbed_stats.x_std:.2f}, {perturbed_stats.y_std:.2f})\n"
        perturbed_stats_text += f"Corr: {perturbed_stats.correlation:.4f}"
        ax4.text(0.02, 0.98, perturbed_stats_text, transform=ax4.transAxes, fontsize=8,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # Perturbed persistence diagram
        ax5 = plt.subplot(3, 3, 5)
        if hasattr(perturbed_diagram, 'h0') and len(perturbed_diagram.h0) > 0:
            ax5.scatter(perturbed_diagram.h0[:, 0], perturbed_diagram.h0[:, 1], 
                       c='red', s=30, alpha=0.7, label='H0 (CC)')
        if hasattr(perturbed_diagram, 'h1') and len(perturbed_diagram.h1) > 0:
            ax5.scatter(perturbed_diagram.h1[:, 0], perturbed_diagram.h1[:, 1], 
                       c='green', s=30, alpha=0.7, label='H1 (Loops)')
        
        # Diagonal line
        max_val = max(ax5.get_xlim()[1], ax5.get_ylim()[1]) if ax5.get_xlim()[1] > 0 else 10
        ax5.plot([0, max_val], [0, max_val], 'k--', alpha=0.5)
        ax5.set_title('Perturbed Persistence Diagram')
        ax5.set_xlabel('Birth')
        ax5.set_ylabel('Death')
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        
        # Perturbed density map
        ax6 = plt.subplot(3, 3, 6)
        im2 = ax6.imshow(perturbed_density, cmap='Reds', origin='lower', aspect='auto')
        ax6.set_title('Perturbed Density Map')
        ax6.set_xlabel('X Grid')
        ax6.set_ylabel('Y Grid')
        plt.colorbar(im2, ax=ax6, fraction=0.046, pad=0.04)
        
        # Row 3: Comparison and Analysis
        # Displacement visualization
        ax7 = plt.subplot(3, 3, 7)
        # Plot displacement vectors (limit for performance and memory)
        max_points = min(len(original_data), 300)  # Reduced limit for memory efficiency
        step = max(1, len(original_data) // max_points)  # Sample points if dataset is large
        for i in range(0, len(original_data), step):
            ax7.plot([original_data[i, 0], perturbed_data[i, 0]], 
                    [original_data[i, 1], perturbed_data[i, 1]], 
                    'gray', alpha=0.3, linewidth=0.5)
        
        ax7.scatter(original_data[:, 0], original_data[:, 1], alpha=0.6, s=20, c='blue', label='Original')
        ax7.scatter(perturbed_data[:, 0], perturbed_data[:, 1], alpha=0.6, s=20, c='red', label='Perturbed')
        ax7.set_title('Displacement Visualization')
        ax7.set_xlabel('X')
        ax7.set_ylabel('Y')
        ax7.legend()
        ax7.grid(True, alpha=0.3)
        
        # Quantitative comparison
        ax8 = plt.subplot(3, 3, 8)
        ax8.axis('off')
        
        # Statistical changes
        mean_change_x = abs(perturbed_stats.x_mean - original_stats.x_mean)
        mean_change_y = abs(perturbed_stats.y_mean - original_stats.y_mean)
        std_change_x = abs(perturbed_stats.x_std - original_stats.x_std)
        std_change_y = abs(perturbed_stats.y_std - original_stats.y_std)
        corr_change = abs(perturbed_stats.correlation - original_stats.correlation)
        
        stats_comparison = f"Statistical Changes\n"
        stats_comparison += f"X Mean: Δ{mean_change_x:.3f}\n"
        stats_comparison += f"Y Mean: Δ{mean_change_y:.3f}\n"
        stats_comparison += f"X Std: Δ{std_change_x:.3f}\n"
        stats_comparison += f"Y Std: Δ{std_change_y:.3f}\n"
        stats_comparison += f"Correlation: Δ{corr_change:.4f}\n\n"
        
        # Topological changes
        h0_cycles_orig = len(original_diagram.h0) if hasattr(original_diagram, 'h0') else 0
        h1_cycles_orig = len(original_diagram.h1) if hasattr(original_diagram, 'h1') else 0
        h0_cycles_pert = len(perturbed_diagram.h0) if hasattr(perturbed_diagram, 'h0') else 0
        h1_cycles_pert = len(perturbed_diagram.h1) if hasattr(perturbed_diagram, 'h1') else 0
        
        topo_comparison = f"Topological Changes\n"
        topo_comparison += f"H0 cycles: {h0_cycles_orig}→{h0_cycles_pert}\n"
        topo_comparison += f"H1 cycles: {h1_cycles_orig}→{h1_cycles_pert}\n\n"
        
        # Density change
        density_change = np.mean(np.abs(perturbed_density - original_density))
        density_comparison = f"Density change: {density_change:.1f}"
        
        comparison_text = stats_comparison + topo_comparison + density_comparison
        ax8.text(0.05, 0.95, comparison_text, transform=ax8.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))
        ax8.set_title('Quantitative Comparison')
        
        # Displacement analysis
        ax9 = plt.subplot(3, 3, 9)
        ax9.axis('off')
        
        # Calculate displacement statistics
        displacements = np.sqrt(np.sum((perturbed_data - original_data) ** 2, axis=1))
        
        displacement_text = f"Displacement Statistics\n\n"
        displacement_text += f"Mean: {np.mean(displacements):.4f}\n"
        displacement_text += f"Max: {np.max(displacements):.4f}\n"
        displacement_text += f"Min: {np.min(displacements):.4f}\n"
        displacement_text += f"Std: {np.std(displacements):.4f}\n"
        displacement_text += f"Total: {np.sum(displacements):.2f}\n\n"
        displacement_text += f"Points displaced:\n"
        displacement_text += f"Avg distance: {np.mean(displacements):.4f}"
        
        ax9.text(0.05, 0.95, displacement_text, transform=ax9.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
        ax9.set_title('Displacement Analysis')
        
        plt.suptitle(title, fontsize=16, y=0.98)
        plt.tight_layout()
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Save the plot with simplified options to avoid memory issues
        try:
            plt.savefig(output_path, dpi=150, format='png')  # Removed bbox_inches='tight' to avoid issues
            print(f"    Saved comprehensive visualization: {os.path.basename(output_path)}")
        except Exception as save_error:
            print(f"    Warning: Could not save {output_path}: {save_error}")
        finally:
            plt.close()  # Important: close the figure to free memory
            plt.clf()    # Clear the current figure
            gc.collect()  # Force garbage collection to free memory