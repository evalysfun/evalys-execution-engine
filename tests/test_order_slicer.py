"""
Tests for order slicer
"""

import pytest
from src.execution.order_slicer import OrderSlicer


def test_order_slicer_init():
    """Test order slicer initialization"""
    slicer = OrderSlicer()
    assert slicer.min_slice_size == 0.01
    assert slicer.max_slice_size == 1.0
    assert slicer.randomize is True


def test_slice_order_small():
    """Test slicing small order (no slicing needed)"""
    slicer = OrderSlicer()
    slices = slicer.slice_order(0.5)
    
    assert len(slices) == 1
    assert slices[0] == 0.5


def test_slice_order_large():
    """Test slicing large order"""
    slicer = OrderSlicer(min_slice_size=0.1, max_slice_size=1.0)
    slices = slicer.slice_order(5.0, num_slices=7)
    
    assert len(slices) == 7
    # Sum should be close to total (may be slightly less if last slice was clamped)
    assert abs(sum(slices) - 5.0) < 0.5  # Allow small deviation for bound enforcement
    assert all(0.1 <= s <= 1.0 for s in slices)  # Within bounds


def test_slice_order_no_randomize():
    """Test slicing without randomization"""
    slicer = OrderSlicer(randomize=False)
    slices = slicer.slice_order(10.0, num_slices=5)
    
    assert len(slices) == 5
    # Should be roughly equal
    assert all(1.9 <= s <= 2.1 for s in slices)


def test_calculate_optimal_slices():
    """Test optimal slice calculation"""
    slicer = OrderSlicer()
    
    # Small amount
    assert slicer.calculate_optimal_slices(0.5, 1.0) == 1
    
    # Large amount
    assert slicer.calculate_optimal_slices(10.0, 2.0) >= 5

