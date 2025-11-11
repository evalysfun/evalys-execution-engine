"""
Example usage of Evalys Execution Engine
"""

import asyncio
from src.execution.execution_engine import ExecutionEngine
from src.execution.order_slicer import OrderSlicer
from src.execution.timing_randomizer import TimingRandomizer
from solders.keypair import Keypair
from solders.instruction import Instruction


async def main():
    """Example usage"""
    print("=" * 60)
    print("Evalys Execution Engine - Example")
    print("=" * 60)
    
    # Initialize engine
    engine = ExecutionEngine(
        rpc_url="https://api.devnet.solana.com",
        use_mev_protection=False  # Disable for example
    )
    
    try:
        # Example 1: Order slicing
        print("\n📋 Example 1: Order Slicing")
        slicer = OrderSlicer(min_slice_size=0.1, max_slice_size=1.0)
        slices = slicer.slice_order(5.0, num_slices=7)
        print(f"   Total amount: 5.0 SOL")
        print(f"   Number of slices: {len(slices)}")
        print(f"   Slices: {[f'{s:.4f}' for s in slices]}")
        print(f"   Min slice: {min(slices):.4f}")
        print(f"   Max slice: {max(slices):.4f}")
        
        # Example 2: Timing randomization
        print("\n📋 Example 2: Timing Randomization")
        randomizer = TimingRandomizer(base_jitter_ms=500, max_jitter_ms=2000)
        delay1 = randomizer.calculate_delay(1000)
        delay2 = randomizer.calculate_delay(1000)
        print(f"   Delay 1: {delay1:.3f} seconds")
        print(f"   Delay 2: {delay2:.3f} seconds")
        print(f"   (Delays are randomized)")
        
        # Example 3: Optimal slice calculation
        print("\n📋 Example 3: Optimal Slice Calculation")
        optimal = slicer.calculate_optimal_slices(10.0, max_single_transaction=2.0)
        print(f"   Total amount: 10.0 SOL")
        print(f"   Max single transaction: 2.0 SOL")
        print(f"   Optimal slices: {optimal}")
        
        # Example 4: Execution configuration
        print("\n📋 Example 4: Execution Configuration")
        config = {
            "order_slicing": True,
            "timing_jitter_ms": 1500,
            "use_mev_protection": False,
            "priority_fee": 10_000
        }
        print(f"   Config: {config}")
        print(f"   Note: Actual execution requires real instructions")
        
        # Example 5: MEV Protection Status
        print("\n📋 Example 5: MEV Protection")
        print(f"   MEV Protection Enabled: {engine.use_mev_protection}")
        if engine.jito_client:
            print(f"   Jito Client: Available")
        if engine.private_router:
            print(f"   Private Router: Available")
        
    finally:
        await engine.close()
    
    print("\n" + "=" * 60)
    print("✅ Examples completed!")
    print("=" * 60)
    print("\n📝 Note: This execution engine provides the framework.")
    print("   Actual transaction execution requires:")
    print("   - Real Solana instructions")
    print("   - Funded wallets")
    print("   - Proper instruction building (from launchpad adapters)")


if __name__ == "__main__":
    asyncio.run(main())

