"""
Execution Engine

Main execution engine that coordinates all execution components.
"""

from typing import Optional, List, Dict, Any
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction
from solders.instruction import Instruction
from solders.signature import Signature
from .order_slicer import OrderSlicer
from .timing_randomizer import TimingRandomizer
from .transaction_builder import TransactionBuilder
from .execution_monitor import ExecutionMonitor
from ..mev.jito_client import JitoClient
from ..mev.private_routing import PrivateRouter
from ..utils.logger import get_logger
import asyncio

logger = get_logger(__name__)


class ExecutionEngine:
    """
    Main execution engine
    
    Coordinates order slicing, timing randomization, MEV protection,
    and transaction execution.
    """
    
    def __init__(
        self,
        rpc_url: str = "https://api.mainnet-beta.solana.com",
        use_mev_protection: bool = True,
        jito_url: Optional[str] = None
    ):
        """
        Initialize execution engine
        
        Args:
            rpc_url: Solana RPC endpoint
            use_mev_protection: Whether to use MEV protection
            jito_url: Optional Jito bundle endpoint
        """
        self.order_slicer = OrderSlicer()
        self.timing_randomizer = TimingRandomizer()
        self.transaction_builder = TransactionBuilder(rpc_url=rpc_url)
        self.execution_monitor = ExecutionMonitor(rpc_url=rpc_url)
        
        self.use_mev_protection = use_mev_protection
        if use_mev_protection:
            self.jito_client = JitoClient(jito_url=jito_url) if jito_url else None
            self.private_router = PrivateRouter()
        else:
            self.jito_client = None
            self.private_router = None
        
        logger.info(
            f"ExecutionEngine initialized: mev_protection={use_mev_protection}"
        )
    
    async def execute_with_privacy(
        self,
        instructions: List[Instruction],
        signers: List[Keypair],
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute transaction with privacy-preserving techniques
        
        Args:
            instructions: List of instructions to execute
            signers: List of signers
            config: Execution configuration
                - order_slicing: bool
                - timing_jitter_ms: int
                - use_mev_protection: bool
                - priority_fee: Optional[int]
            
        Returns:
            Dictionary with execution results
        """
        order_slicing = config.get("order_slicing", False)
        timing_jitter = config.get("timing_jitter_ms", 1000)
        use_mev = config.get("use_mev_protection", self.use_mev_protection)
        priority_fee = config.get("priority_fee")
        
        try:
            # Build transaction
            transaction = await self.transaction_builder.build_transaction(
                instructions,
                signers,
                priority_fee=priority_fee
            )
            
            # Apply timing jitter if needed
            if timing_jitter > 0:
                delay = self.timing_randomizer.calculate_delay(timing_jitter)
                await asyncio.sleep(delay)
                logger.debug(f"Applied timing jitter: {delay:.2f}s")
            
            # Execute with MEV protection if enabled
            if use_mev and self.jito_client:
                signature = await self._execute_with_jito(transaction)
            elif use_mev and self.private_router:
                signature = await self._execute_with_private_routing(transaction)
            else:
                signature = await self._execute_normal(transaction)
            
            # Monitor execution
            monitor_result = await self.execution_monitor.monitor_transaction(signature)
            
            return {
                "success": monitor_result.get("confirmed", False),
                "signature": str(signature),
                "status": monitor_result.get("status"),
                "error": monitor_result.get("error")
            }
            
        except Exception as e:
            logger.error(f"Error executing transaction: {e}")
            raise
    
    async def execute_sliced(
        self,
        instruction_slices: List[List[Instruction]],
        signers: List[Keypair],
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Execute multiple transaction slices with privacy
        
        Args:
            instruction_slices: List of instruction lists (slices)
            signers: List of signers
            config: Execution configuration
            
        Returns:
            List of execution results
        """
        results = []
        timing_jitter = config.get("timing_jitter_ms", 1000)
        
        for i, instructions in enumerate(instruction_slices):
            # Add jitter between slices
            if i > 0 and timing_jitter > 0:
                delay = self.timing_randomizer.calculate_delay(timing_jitter)
                await asyncio.sleep(delay)
                logger.debug(f"Jitter between slice {i-1} and {i}: {delay:.2f}s")
            
            # Execute slice
            result = await self.execute_with_privacy(instructions, signers, config)
            results.append(result)
        
        logger.info(f"Executed {len(results)} slices: {sum(1 for r in results if r['success'])} successful")
        
        return results
    
    async def _execute_normal(
        self,
        transaction: Transaction
    ) -> Signature:
        """
        Execute transaction normally (no MEV protection)
        
        Args:
            transaction: Transaction to execute
            
        Returns:
            Transaction signature
        """
        await self.transaction_builder.connect()
        
        try:
            from solana.rpc.commitment import Confirmed
            # Send transaction using AsyncClient
            response = await self.transaction_builder.client.send_transaction(
                transaction,
                commitment=Confirmed
            )
            
            signature = response.value
            logger.info(f"Transaction sent: {signature}")
            
            return signature
            
        except Exception as e:
            logger.error(f"Error sending transaction: {e}")
            raise
    
    async def _execute_with_jito(
        self,
        transaction: Transaction
    ) -> Signature:
        """
        Execute transaction via Jito bundle
        
        Args:
            transaction: Transaction to execute
            
        Returns:
            Transaction signature
        """
        if not self.jito_client:
            # Fallback to normal execution
            return await self._execute_normal(transaction)
        
        try:
            # Create Jito bundle
            bundle = await self.jito_client.create_bundle([transaction])
            
            # Submit bundle
            signature = await self.jito_client.submit_bundle(bundle)
            
            logger.info(f"Transaction sent via Jito: {signature}")
            
            return signature
            
        except Exception as e:
            logger.error(f"Error executing with Jito: {e}")
            # Fallback to normal execution
            return await self._execute_normal(transaction)
    
    async def _execute_with_private_routing(
        self,
        transaction: Transaction
    ) -> Signature:
        """
        Execute transaction via private routing
        
        Args:
            transaction: Transaction to execute
            
        Returns:
            Transaction signature
        """
        if not self.private_router:
            return await self._execute_normal(transaction)
        
        try:
            # Route through private mempool
            signature = await self.private_router.route_transaction(transaction)
            
            logger.info(f"Transaction routed privately: {signature}")
            
            return signature
            
        except Exception as e:
            logger.error(f"Error with private routing: {e}")
            # Fallback to normal execution
            return await self._execute_normal(transaction)
    
    async def close(self):
        """Close connections and cleanup"""
        await self.transaction_builder.disconnect()
        await self.execution_monitor.disconnect()
        if self.jito_client:
            await self.jito_client.close()
        logger.info("ExecutionEngine closed")

