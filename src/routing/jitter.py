"""
Timing Jitter

Applies timing jitter and batching rules for privacy-preserving execution.
"""

import random
from typing import List, Dict, Any
from dataclasses import dataclass
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class JitterSchedule:
    """Schedule entry for timing jitter"""
    slice_index: int
    delay_seconds: float
    jitter_range_ms: int


def apply_timing_jitter(
    num_slices: int,
    timing_jitter_ms: int,
    distribution: str = "uniform"
) -> List[JitterSchedule]:
    """
    Apply timing jitter to execution schedule
    
    Args:
        num_slices: Number of slices to schedule
        timing_jitter_ms: Maximum jitter in milliseconds
        distribution: "uniform" | "gaussian"
        
    Returns:
        List of jitter schedules
    """
    schedules = []
    base_delay = timing_jitter_ms / 1000.0  # Convert to seconds
    
    for i in range(num_slices):
        if distribution == "gaussian":
            # Gaussian distribution centered at base_delay/2
            delay = random.gauss(base_delay / 2, base_delay / 4)
            # Clamp to [0, base_delay]
            delay = max(0, min(delay, base_delay))
        else:
            # Uniform distribution
            delay = random.uniform(0, base_delay)
        
        schedules.append(JitterSchedule(
            slice_index=i,
            delay_seconds=delay,
            jitter_range_ms=timing_jitter_ms
        ))
    
    logger.debug(f"Generated {len(schedules)} jitter schedules (max: {base_delay:.3f}s)")
    
    return schedules


def apply_batching_rules(
    slices: List[float],
    timing_jitter_ms: int
) -> List[Dict[str, Any]]:
    """
    Apply batching rules to slices
    
    Combines slicing with timing jitter to create execution schedule.
    
    Args:
        slices: List of slice amounts
        timing_jitter_ms: Maximum jitter in milliseconds
        
    Returns:
        List of scheduled slices with timing
    """
    schedules = apply_timing_jitter(len(slices), timing_jitter_ms)
    
    execution_schedule = []
    for i, (slice_amount, schedule) in enumerate(zip(slices, schedules)):
        execution_schedule.append({
            "slice_index": i,
            "amount": slice_amount,
            "delay_seconds": schedule.delay_seconds,
            "cumulative_delay": sum(s.delay_seconds for s in schedules[:i+1])
        })
    
    logger.info(f"Created execution schedule for {len(slices)} slices")
    
    return execution_schedule

