"""
Timing Randomizer

Adds random timing jitter to prevent pattern detection.
"""

import random
from datetime import datetime, timedelta
from typing import Optional, List
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TimingRandomizer:
    """
    Randomizes timing to prevent pattern detection
    """
    
    def __init__(
        self,
        base_jitter_ms: int = 100,
        max_jitter_ms: int = 2000,
        use_gaussian: bool = True
    ):
        """
        Initialize timing randomizer
        
        Args:
            base_jitter_ms: Base jitter in milliseconds
            max_jitter_ms: Maximum jitter in milliseconds
            use_gaussian: Use Gaussian distribution (more natural)
        """
        self.base_jitter_ms = base_jitter_ms
        self.max_jitter_ms = max_jitter_ms
        self.use_gaussian = use_gaussian
        logger.info(
            f"TimingRandomizer initialized: base={base_jitter_ms}ms, "
            f"max={max_jitter_ms}ms, gaussian={use_gaussian}"
        )
    
    def add_jitter(
        self,
        base_time: Optional[datetime] = None,
        jitter_range_ms: Optional[int] = None
    ) -> datetime:
        """
        Add jitter to a base time
        
        Args:
            base_time: Base time (uses current time if None)
            jitter_range_ms: Jitter range in milliseconds (uses max_jitter if None)
            
        Returns:
            Time with jitter added
        """
        if base_time is None:
            base_time = datetime.utcnow()
        
        if jitter_range_ms is None:
            jitter_range_ms = self.max_jitter_ms
        
        # Generate jitter
        if self.use_gaussian:
            # Gaussian distribution (more natural)
            jitter_ms = self._gaussian_jitter(jitter_range_ms)
        else:
            # Uniform distribution
            jitter_ms = random.uniform(0, jitter_range_ms)
        
        # Add jitter
        jitter_delta = timedelta(milliseconds=jitter_ms)
        jittered_time = base_time + jitter_delta
        
        logger.debug(f"Added jitter: {jitter_ms:.0f}ms to {base_time}")
        
        return jittered_time
    
    def _gaussian_jitter(self, max_jitter_ms: int) -> float:
        """
        Generate jitter using Gaussian distribution
        
        Args:
            max_jitter_ms: Maximum jitter in milliseconds
            
        Returns:
            Jitter value in milliseconds
        """
        # Use normal distribution centered at max_jitter/2
        # with std dev of max_jitter/4
        mean = max_jitter_ms / 2
        std_dev = max_jitter_ms / 4
        
        jitter = random.gauss(mean, std_dev)
        
        # Clamp to 0-max range
        return max(0, min(max_jitter_ms, jitter))
    
    def randomize_sequence(
        self,
        times: List[datetime],
        jitter_range_ms: int
    ) -> List[datetime]:
        """
        Randomize a sequence of times
        
        Args:
            times: List of base times
            jitter_range_ms: Jitter range in milliseconds
            
        Returns:
            List of randomized times
        """
        randomized = []
        for time in times:
            randomized.append(self.add_jitter(time, jitter_range_ms))
        
        # Sort to maintain order but with jitter
        randomized.sort()
        
        return randomized
    
    def calculate_delay(self, jitter_range_ms: int) -> float:
        """
        Calculate delay in seconds for async operations
        
        Args:
            jitter_range_ms: Jitter range in milliseconds
            
        Returns:
            Delay in seconds
        """
        jitter_ms = self._gaussian_jitter(jitter_range_ms) if self.use_gaussian else random.uniform(0, jitter_range_ms)
        return jitter_ms / 1000.0  # Convert to seconds

