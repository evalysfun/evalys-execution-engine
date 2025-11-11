"""
Tests for timing randomizer
"""

import pytest
from datetime import datetime
from src.execution.timing_randomizer import TimingRandomizer


def test_timing_randomizer_init():
    """Test timing randomizer initialization"""
    randomizer = TimingRandomizer()
    assert randomizer.base_jitter_ms == 100
    assert randomizer.max_jitter_ms == 2000
    assert randomizer.use_gaussian is True


def test_add_jitter():
    """Test adding jitter to time"""
    randomizer = TimingRandomizer(max_jitter_ms=1000)
    base_time = datetime.utcnow()
    
    jittered = randomizer.add_jitter(base_time, 500)
    
    # Should be after base time
    assert jittered >= base_time
    
    # Should be within jitter range
    diff_ms = (jittered - base_time).total_seconds() * 1000
    assert 0 <= diff_ms <= 500


def test_calculate_delay():
    """Test delay calculation"""
    randomizer = TimingRandomizer(max_jitter_ms=1000)
    
    delay = randomizer.calculate_delay(1000)
    
    # Should return delay in seconds
    assert 0 <= delay <= 1.0


def test_randomize_sequence():
    """Test randomizing sequence of times"""
    randomizer = TimingRandomizer(max_jitter_ms=100)
    base_times = [datetime.utcnow() for _ in range(5)]
    
    randomized = randomizer.randomize_sequence(base_times, 100)
    
    assert len(randomized) == len(base_times)
    # Should be sorted (maintains order)
    assert randomized == sorted(randomized)

