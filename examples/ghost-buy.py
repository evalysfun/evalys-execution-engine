"""
Ghost Buy Example

End-to-end example demonstrating ghost buy execution with privacy-preserving techniques.

This example shows:
1. Intent creation and validation
2. Privacy config selection
3. Order slicing
4. Timing jitter application
5. Route selection
6. Transaction building (simulated)
7. Execution receipt generation
"""

import asyncio
import time
from src.intents.envelope import IntentEnvelopeV1, validate_intent
from src.intents.nullifier import NullifierStore, compute_nullifier
from src.execution.order_slicer import OrderSlicer
from src.execution.timing_randomizer import TimingRandomizer
from src.routing.relay_selector import select_route
from src.routing.jitter import apply_timing_jitter, apply_batching_rules
from src.receipts.models import ExecutionReceipt


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


async def main():
    """Main example function"""
    print_section("EVALYS EXECUTION ENGINE - GHOST BUY EXAMPLE")
    
    # ============================================================
    # Step 1: Create and Validate Intent
    # ============================================================
    print_section("Step 1: Intent Creation & Validation")
    
    intent = IntentEnvelopeV1(
        intent_id=f"intent-{int(time.time())}",
        user_id="anon-user-123",
        token_mint="TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
        launchpad="pumpfun",
        action="buy",
        amount_sol=5.0,
        max_slippage_bps=100,
        deadline=int(time.time()) + 3600,  # 1 hour from now
        created_at=int(time.time())
    )
    
    # Validate intent
    validated_intent = validate_intent(intent)
    print(f"✅ Intent validated:")
    print(f"   Intent ID: {validated_intent.intent_id}")
    print(f"   Token: {validated_intent.token_mint[:16]}...")
    print(f"   Launchpad: {validated_intent.launchpad}")
    print(f"   Action: {validated_intent.action}")
    print(f"   Amount: {validated_intent.amount_sol} SOL")
    
    # ============================================================
    # Step 2: Check Nullifier (Replay Guard)
    # ============================================================
    print_section("Step 2: Replay Guard (Nullifier Check)")
    
    nullifier_store = NullifierStore()
    nullifier = compute_nullifier(validated_intent)
    
    if nullifier_store.check(nullifier):
        print(f"❌ Replay detected! Nullifier: {nullifier[:16]}...")
        return
    else:
        print(f"✅ No replay detected")
        print(f"   Nullifier: {nullifier[:16]}...")
    
    # ============================================================
    # Step 3: Fetch Privacy Config
    # ============================================================
    print_section("Step 3: Privacy Configuration")
    
    # Simulated privacy config (in real usage, fetch from Privacy Engine)
    privacy_config = {
        "privacy_mode": "max_ghost",
        "order_slicing": True,
        "num_slices": 7,
        "timing_jitter_ms": 1500,
        "use_mev_protection": True,
        "routing_strategy": "relay",
        "priority_fee": 10_000
    }
    
    print(f"✅ Privacy config selected:")
    print(f"   Mode: {privacy_config['privacy_mode']}")
    print(f"   Order Slicing: {privacy_config['order_slicing']}")
    print(f"   Number of Slices: {privacy_config['num_slices']}")
    print(f"   Timing Jitter: {privacy_config['timing_jitter_ms']}ms")
    print(f"   Routing Strategy: {privacy_config['routing_strategy']}")
    
    # ============================================================
    # Step 4: Select Route/Relays
    # ============================================================
    print_section("Step 4: Route Selection")
    
    relay_pool = [
        "https://relay1.example.com",
        "https://relay2.example.com",
        "https://relay3.example.com"
    ]
    
    route = select_route(
        routing_strategy=privacy_config["routing_strategy"],
        relay_pool=relay_pool
    )
    
    print(f"✅ Route selected:")
    print(f"   Strategy: {route['strategy']}")
    print(f"   Endpoint: {route['endpoint']}")
    print(f"   Hops: {len(route['hops'])}")
    
    # ============================================================
    # Step 5: Apply Timing Jitter / Batching Rules
    # ============================================================
    print_section("Step 5: Order Slicing & Timing Jitter")
    
    if privacy_config["order_slicing"]:
        slicer = OrderSlicer(min_slice_size=0.1, max_slice_size=1.0)
        slices = slicer.slice_order(
            validated_intent.amount_sol,
            privacy_config["num_slices"]
        )
        
        print(f"✅ Order sliced into {len(slices)} pieces:")
        for i, slice_amount in enumerate(slices):
            print(f"   Slice {i+1}: {slice_amount:.4f} SOL")
        
        # Apply timing jitter
        execution_schedule = apply_batching_rules(
            slices,
            privacy_config["timing_jitter_ms"]
        )
        
        print(f"\n✅ Timing jitter applied:")
        for entry in execution_schedule[:3]:  # Show first 3
            print(f"   Slice {entry['slice_index']+1}: "
                  f"{entry['amount']:.4f} SOL, "
                  f"delay: {entry['delay_seconds']:.3f}s")
        if len(execution_schedule) > 3:
            print(f"   ... and {len(execution_schedule) - 3} more slices")
    else:
        slices = [validated_intent.amount_sol]
        execution_schedule = [{"slice_index": 0, "amount": validated_intent.amount_sol, "delay_seconds": 0}]
        print(f"✅ No slicing (single transaction)")
    
    # ============================================================
    # Step 6: Build Transaction (Simulated)
    # ============================================================
    print_section("Step 6: Transaction Building (Simulated)")
    
    print(f"✅ Transaction would be built with:")
    print(f"   Instructions: {len(slices)} instruction(s)")
    print(f"   Priority Fee: {privacy_config['priority_fee']} lamports")
    print(f"   Route: {route['strategy']}")
    print(f"   Note: Actual transaction building requires launchpad adapter")
    
    # ============================================================
    # Step 7: Simulate Transaction (Simulated)
    # ============================================================
    print_section("Step 7: Transaction Simulation (Simulated)")
    
    print(f"✅ Transaction simulation would check:")
    print(f"   - Compute units")
    print(f"   - Account changes")
    print(f"   - Slippage constraints")
    print(f"   Note: Actual simulation requires RPC connection")
    
    # ============================================================
    # Step 8: Submit Transaction (Simulated)
    # ============================================================
    print_section("Step 8: Transaction Submission (Simulated)")
    
    # Simulated signature
    signature = "5" * 88  # Placeholder signature
    
    print(f"✅ Transaction would be submitted via:")
    print(f"   Route: {route['strategy']}")
    print(f"   Endpoint: {route['endpoint'] or 'Direct RPC'}")
    print(f"   Signature: {signature[:16]}... (simulated)")
    
    # ============================================================
    # Step 9: Return Receipt + Nullifier Commit
    # ============================================================
    print_section("Step 9: Execution Receipt")
    
    receipt = ExecutionReceipt(
        intent_id=validated_intent.intent_id,
        signature=signature,
        nullifier=nullifier,
        route_used=route["strategy"],
        slices_executed=len(slices),
        timestamp=int(time.time()),
        status="pending",
        proof_references=None
    )
    
    # Commit nullifier
    nullifier_store.commit(nullifier)
    
    print(f"✅ Execution receipt created:")
    print(f"   Intent ID: {receipt.intent_id}")
    print(f"   Signature: {receipt.signature[:16]}...")
    print(f"   Nullifier: {receipt.nullifier[:16]}...")
    print(f"   Route: {receipt.route_used}")
    print(f"   Slices: {receipt.slices_executed}")
    print(f"   Status: {receipt.status}")
    
    # ============================================================
    # Summary
    # ============================================================
    print_section("SUMMARY")
    
    print(f"✅ Ghost buy execution prepared:")
    print(f"   - Intent validated and nullifier checked")
    print(f"   - Privacy config: {privacy_config['privacy_mode']}")
    print(f"   - Order sliced into {len(slices)} pieces")
    print(f"   - Route: {route['strategy']}")
    print(f"   - Receipt generated")
    print(f"\n📝 Note: This is a demonstration. Actual execution requires:")
    print(f"   - Real Solana instructions (from launchpad adapter)")
    print(f"   - Funded wallet")
    print(f"   - RPC connection")
    print(f"   - Transaction signing and submission")


if __name__ == "__main__":
    asyncio.run(main())

