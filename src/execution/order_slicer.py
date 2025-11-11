"""
Order Slicer

Fragments large orders into smaller, randomized pieces.
"""

import random
from typing import List, Optional
from ..utils.logger import get_logger

logger = get_logger(__name__)


class OrderSlicer:
    """
    Slices large orders into smaller fragments
    """
    
    def __init__(
        self,
        min_slice_size: float = 0.01,
        max_slice_size: float = 1.0,
        randomize: bool = True
    ):
        """
        Initialize order slicer
        
        Args:
            min_slice_size: Minimum slice size
            max_slice_size: Maximum slice size
            randomize: Whether to randomize slice sizes
        """
        self.min_slice_size = min_slice_size
        self.max_slice_size = max_slice_size
        self.randomize = randomize
        logger.info(
            f"OrderSlicer initialized: min={min_slice_size}, max={max_slice_size}, "
            f"randomize={randomize}"
        )
    
    def slice_order(
        self,
        total_amount: float,
        num_slices: Optional[int] = None
    ) -> List[float]:
        """
        Slice order into fragments
        
        Args:
            total_amount: Total order amount
            num_slices: Number of slices (auto-calculated if None)
            
        Returns:
            List of slice amounts
        """
        if total_amount <= self.max_slice_size:
            # No need to slice
            return [total_amount]
        
        # Calculate number of slices if not provided
        if num_slices is None:
            num_slices = max(2, int(total_amount / self.max_slice_size) + 1)
        
        slices = []
        remaining = total_amount
        
        if self.randomize:
            # Random slice sizes
            # Ensure last slice will be within bounds by constraining earlier slices
            for i in range(num_slices - 1):
                # Calculate how much we need to reserve for remaining slices
                # Last slice must be <= max_slice_size
                slices_remaining = num_slices - i - 1  # Including the last slice
                
                # We need to ensure: remaining - this_slice >= min_for_remaining + max_for_last
                # Where min_for_remaining = min_slice_size * (slices_remaining - 1) for slices before last
                # And max_for_last = max_slice_size for the last slice
                min_for_remaining = self.min_slice_size * (slices_remaining - 1)  # For slices before last
                max_for_last = self.max_slice_size  # Last slice max
                
                # Maximum we can take for this slice
                # this_slice <= remaining - min_for_remaining - max_for_last
                max_available = remaining - min_for_remaining - max_for_last
                
                # Ensure we can at least take min_slice_size
                if max_available < self.min_slice_size:
                    # Can't satisfy constraints - use minimum and hope it works
                    # (This might cause last slice to exceed max, but we'll handle it later)
                    slice_size = self.min_slice_size
                else:
                    # Clamp to valid range [min_slice_size, min(max_slice_size, max_available)]
                    max_available = min(self.max_slice_size, max_available)
                    slice_size = random.uniform(self.min_slice_size, max_available)
                
                slice_size = round(slice_size, 8)  # Round to 8 decimals
                slices.append(slice_size)
                remaining -= slice_size
            
            # Last slice gets remainder
            # Clamp to max_slice_size if needed (shouldn't happen with correct constraints)
            last_slice = round(min(remaining, self.max_slice_size), 8)
            slices.append(last_slice)
            
            # If we clamped, log a warning (indicates constraint calculation issue)
            if remaining > self.max_slice_size:
                logger.warning(
                    f"Last slice clamped: {remaining} -> {last_slice}. "
                    f"Total may not sum exactly due to constraint enforcement."
                )
        else:
            # Equal slices
            slice_size = total_amount / num_slices
            slices = [round(slice_size, 8)] * (num_slices - 1)
            # Last slice gets any remainder
            slices.append(round(total_amount - sum(slices), 8))
        
        # Shuffle to avoid patterns
        if self.randomize:
            random.shuffle(slices)
        
        logger.debug(
            f"Sliced order: {total_amount} into {len(slices)} slices "
            f"(min: {min(slices):.6f}, max: {max(slices):.6f})"
        )
        
        return slices
    
    def calculate_optimal_slices(
        self,
        total_amount: float,
        max_single_transaction: float = 1.0
    ) -> int:
        """
        Calculate optimal number of slices
        
        Args:
            total_amount: Total order amount
            max_single_transaction: Maximum size for single transaction
            
        Returns:
            Optimal number of slices
        """
        if total_amount <= max_single_transaction:
            return 1
        
        # Calculate based on amount
        num_slices = int(total_amount / max_single_transaction) + 1
        
        # Ensure minimum of 2 slices for large orders
        return max(2, num_slices)

