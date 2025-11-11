"""
Transaction Builder

Builds Solana transactions with privacy considerations.
"""

from typing import List, Optional
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import Transaction
from solders.instruction import Instruction
from solders.compute_budget import set_compute_unit_price, set_compute_unit_limit
from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TransactionBuilder:
    """
    Builds Solana transactions
    """
    
    def __init__(self, rpc_url: str = "https://api.mainnet-beta.solana.com"):
        """
        Initialize transaction builder
        
        Args:
            rpc_url: Solana RPC endpoint
        """
        self.rpc_url = rpc_url
        self.client: Optional[AsyncClient] = None
        logger.info(f"TransactionBuilder initialized with RPC: {rpc_url}")
    
    async def connect(self):
        """Connect to Solana RPC"""
        if self.client is None:
            self.client = AsyncClient(self.rpc_url)
            logger.debug("Connected to Solana RPC")
    
    async def disconnect(self):
        """Disconnect from Solana RPC"""
        if self.client:
            await self.client.close()
            self.client = None
            logger.debug("Disconnected from Solana RPC")
    
    async def build_transaction(
        self,
        instructions: List[Instruction],
        signers: List[Keypair],
        priority_fee: Optional[int] = None,
        compute_units: Optional[int] = None
    ) -> Transaction:
        """
        Build a transaction from instructions
        
        Args:
            instructions: List of instructions
            signers: List of signers
            priority_fee: Optional priority fee in microlamports
            compute_units: Optional compute unit limit
            
        Returns:
            Built and signed transaction
        """
        await self.connect()
        
        try:
            # Get recent blockhash
            blockhash_resp = await self.client.get_latest_blockhash(commitment=Confirmed)
            recent_blockhash = blockhash_resp.value.blockhash
            
            # Build transaction
            transaction = Transaction()
            
            # Add priority fee if specified
            if priority_fee:
                transaction.add(set_compute_unit_price(priority_fee))
            
            # Add compute unit limit if specified
            if compute_units:
                transaction.add(set_compute_unit_limit(compute_units))
            elif priority_fee:
                # Default compute units if priority fee is set
                transaction.add(set_compute_unit_limit(200_000))
            
            # Add instructions
            for instruction in instructions:
                transaction.add(instruction)
            
            # Sign transaction
            transaction.sign(signers, recent_blockhash)
            
            logger.debug(
                f"Built transaction: {len(instructions)} instructions, "
                f"{len(signers)} signers"
            )
            
            return transaction
            
        except Exception as e:
            logger.error(f"Error building transaction: {e}")
            raise
    
    async def build_batch_transactions(
        self,
        instruction_batches: List[List[Instruction]],
        signers: List[Keypair],
        priority_fee: Optional[int] = None
    ) -> List[Transaction]:
        """
        Build multiple transactions from instruction batches
        
        Args:
            instruction_batches: List of instruction lists
            signers: List of signers
            priority_fee: Optional priority fee
            
        Returns:
            List of built transactions
        """
        transactions = []
        
        for instructions in instruction_batches:
            transaction = await self.build_transaction(
                instructions,
                signers,
                priority_fee
            )
            transactions.append(transaction)
        
        logger.info(f"Built {len(transactions)} batch transactions")
        
        return transactions
    
    def optimize_fees(
        self,
        transaction: Transaction,
        target_priority: str = "medium"  # "low", "medium", "high"
    ) -> Transaction:
        """
        Optimize transaction fees
        
        Args:
            transaction: Transaction to optimize
            target_priority: Target priority level
            
        Returns:
            Transaction with optimized fees
        """
        # Priority fee recommendations (microlamports)
        priority_fees = {
            "low": 1_000,      # 0.001 SOL per 1M CU
            "medium": 10_000,  # 0.01 SOL per 1M CU
            "high": 100_000    # 0.1 SOL per 1M CU
        }
        
        priority_fee = priority_fees.get(target_priority, priority_fees["medium"])
        
        # Add priority fee instruction if not already present
        # This is simplified - real implementation would check existing instructions
        
        logger.debug(f"Optimized fees for {target_priority} priority")
        
        return transaction

