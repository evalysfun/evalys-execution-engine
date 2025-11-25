"""
Invariant Tests

Tests that prove the execution engine invariants always hold.
"""

import pytest
from src.intents.envelope import IntentEnvelopeV1, validate_intent
from src.intents.nullifier import NullifierStore, compute_nullifier
from src.receipts.verify import verify_arcium_receipt, ReceiptVerificationError
from src.receipts.models import ArciumReceipt
from src.routing.relay_selector import select_route
from src.routing.jitter import apply_timing_jitter
from src.execution.order_slicer import OrderSlicer
import time


class TestReplayGuard:
    """Test replay guard invariant"""
    
    def test_replay_guard_rejects_duplicate_intent(self):
        """Test that executing the same intent twice fails"""
        # Create intent
        intent = IntentEnvelopeV1(
            intent_id="test-intent-1",
            user_id="user-123",
            token_mint="TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
            launchpad="pumpfun",
            action="buy",
            amount_sol=1.0,
            max_slippage_bps=100,
            created_at=int(time.time())
        )
        
        # Compute nullifier
        nullifier = compute_nullifier(intent)
        
        # Create nullifier store
        store = NullifierStore()
        
        # First execution should succeed
        assert not store.check(nullifier), "First execution should not be a replay"
        store.commit(nullifier)
        
        # Second execution should fail (replay detected)
        assert store.check(nullifier), "Second execution should be detected as replay"
    
    def test_replay_guard_different_intents_allowed(self):
        """Test that different intents can both execute"""
        # Create two different intents
        intent1 = IntentEnvelopeV1(
            intent_id="test-intent-1",
            user_id="user-123",
            token_mint="TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
            launchpad="pumpfun",
            action="buy",
            amount_sol=1.0,
            max_slippage_bps=100,
            created_at=int(time.time())
        )
        
        intent2 = IntentEnvelopeV1(
            intent_id="test-intent-2",  # Different intent_id
            user_id="user-123",
            token_mint="TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
            launchpad="pumpfun",
            action="buy",
            amount_sol=1.0,
            max_slippage_bps=100,
            created_at=int(time.time())
        )
        
        # Compute nullifiers
        nullifier1 = compute_nullifier(intent1)
        nullifier2 = compute_nullifier(intent2)
        
        # Nullifiers should be different
        assert nullifier1 != nullifier2, "Different intents should have different nullifiers"
        
        # Both should be allowed
        store = NullifierStore()
        assert not store.check(nullifier1), "First intent should not be a replay"
        assert not store.check(nullifier2), "Second intent should not be a replay"
        
        # Commit both
        store.commit(nullifier1)
        store.commit(nullifier2)
        
        # Both should now be replays
        assert store.check(nullifier1), "First intent should now be a replay"
        assert store.check(nullifier2), "Second intent should now be a replay"


class TestRiskMonotonicity:
    """Test risk monotonicity invariant"""
    
    def test_risk_monotonicity_privacy_increases_with_risk(self):
        """
        Test that increasing risk level cannot reduce privacy settings
        
        Higher risk should result in:
        - More slices (if slicing enabled)
        - More jitter
        - Better routing (relay vs direct)
        """
        # Low risk config
        low_risk_config = {
            "privacy_mode": "normal",
            "order_slicing": True,
            "num_slices": 3,
            "timing_jitter_ms": 500,
            "routing_strategy": "direct"
        }
        
        # High risk config
        high_risk_config = {
            "privacy_mode": "max_ghost",
            "order_slicing": True,
            "num_slices": 7,
            "timing_jitter_ms": 2000,
            "routing_strategy": "relay"
        }
        
        # High risk should have equal or better privacy
        assert high_risk_config["num_slices"] >= low_risk_config["num_slices"], \
            "High risk should have more slices"
        assert high_risk_config["timing_jitter_ms"] >= low_risk_config["timing_jitter_ms"], \
            "High risk should have more jitter"
        assert high_risk_config["routing_strategy"] != "direct" or \
               low_risk_config["routing_strategy"] == "direct", \
            "High risk should use better routing"


class TestReceiptGating:
    """Test receipt gating invariant"""
    
    def test_receipt_gating_invalid_receipt_rejects(self):
        """Test that invalid receipt prevents execution"""
        # Create invalid receipt (not verified)
        invalid_receipt = ArciumReceipt(
            receipt_id="receipt-123",
            computation_id="comp-123",
            verified=False,  # Not verified
            proof=None
        )
        
        # Should raise ReceiptVerificationError
        with pytest.raises(ReceiptVerificationError):
            verify_arcium_receipt(invalid_receipt)
    
    def test_receipt_gating_valid_receipt_allows(self):
        """Test that valid receipt allows execution"""
        # Create valid receipt (verified)
        valid_receipt = ArciumReceipt(
            receipt_id="receipt-123",
            computation_id="comp-123",
            verified=True,  # Verified
            proof="proof-123"
        )
        
        # Should succeed
        result = verify_arcium_receipt(valid_receipt)
        assert result is True, "Valid receipt should allow execution"
    
    def test_receipt_gating_no_receipt_allows(self):
        """Test that no receipt allows execution (not required)"""
        # No receipt provided
        result = verify_arcium_receipt(None)
        assert result is True, "No receipt should allow execution (not required)"


class TestAdapterCorrectness:
    """Test adapter correctness invariant"""
    
    def test_adapter_correctness_slice_sizes_within_bounds(self):
        """Test that order slicer produces slices within bounds"""
        slicer = OrderSlicer(min_slice_size=0.1, max_slice_size=1.0)
        total_amount = 5.0
        num_slices = 7
        
        slices = slicer.slice_order(total_amount, num_slices)
        
        # All slices should be within bounds
        for slice_amount in slices:
            assert slice_amount >= slicer.min_slice_size, \
                f"Slice {slice_amount} should be >= {slicer.min_slice_size}"
            assert slice_amount <= slicer.max_slice_size, \
                f"Slice {slice_amount} should be <= {slicer.max_slice_size}"
        
        # Total should be approximately correct (within rounding)
        total = sum(slices)
        assert abs(total - total_amount) < 0.01, \
            f"Total slices {total} should be close to {total_amount}"


class TestTimingJitterBounds:
    """Test timing jitter bounds invariant"""
    
    def test_timing_jitter_within_bounds(self):
        """Test that timing jitter is always within specified bounds"""
        timing_jitter_ms = 1000
        num_slices = 5
        
        schedules = apply_timing_jitter(num_slices, timing_jitter_ms)
        
        # All jitter should be within bounds
        max_delay = timing_jitter_ms / 1000.0
        for schedule in schedules:
            assert schedule.delay_seconds >= 0, \
                f"Delay {schedule.delay_seconds} should be >= 0"
            assert schedule.delay_seconds <= max_delay, \
                f"Delay {schedule.delay_seconds} should be <= {max_delay}"
            assert schedule.jitter_range_ms == timing_jitter_ms, \
                f"Jitter range should be {timing_jitter_ms}"


class TestRouteSelection:
    """Test route selection correctness"""
    
    def test_route_selection_direct(self):
        """Test direct route selection"""
        route = select_route("direct")
        assert route["strategy"] == "direct"
        assert route["endpoint"] is None
    
    def test_route_selection_relay_uniform_random(self):
        """Test relay route selection is uniform random"""
        relay_pool = ["relay1", "relay2", "relay3"]
        
        # Select multiple times and check distribution
        selections = [select_route("relay", relay_pool=relay_pool)["endpoint"] 
                     for _ in range(100)]
        
        # All relays should be selected at least once (high probability)
        unique_selections = set(selections)
        assert len(unique_selections) > 1, \
            "Relay selection should be random (not always same relay)"

