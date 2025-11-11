"""
Execution Monitor

Monitors transaction execution status and handles retries.
"""

from typing import Optional, Dict, Any
import asyncio
from solders.signature import Signature
from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed
from datetime import datetime, timedelta
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ExecutionMonitor:
    """
    Monitors transaction execution
    """
    
    def __init__(
        self,
        rpc_url: str = "https://api.mainnet-beta.solana.com",
        max_retries: int = 3,
        retry_delay_seconds: float = 2.0
    ):
        """
        Initialize execution monitor
        
        Args:
            rpc_url: Solana RPC endpoint
            max_retries: Maximum number of retries
            retry_delay_seconds: Delay between retries
        """
        self.rpc_url = rpc_url
        self.max_retries = max_retries
        self.retry_delay_seconds = retry_delay_seconds
        self.client: Optional[AsyncClient] = None
        logger.info(
            f"ExecutionMonitor initialized: max_retries={max_retries}, "
            f"retry_delay={retry_delay_seconds}s"
        )
    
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
    
    async def monitor_transaction(
        self,
        signature: Signature,
        timeout_seconds: int = 60
    ) -> Dict[str, Any]:
        """
        Monitor transaction until confirmed or timeout
        
        Args:
            signature: Transaction signature
            timeout_seconds: Timeout in seconds
            
        Returns:
            Dictionary with execution status
        """
        await self.connect()
        
        start_time = datetime.utcnow()
        timeout = timedelta(seconds=timeout_seconds)
        
        while True:
            try:
                # Check transaction status
                response = await self.client.get_signature_status(signature, commitment=Confirmed)
                status = response.value
                
                if status is None:
                    # Transaction not found yet
                    elapsed = datetime.utcnow() - start_time
                    if elapsed > timeout:
                        return {
                            "signature": str(signature),
                            "status": "timeout",
                            "confirmed": False,
                            "error": "Transaction confirmation timeout"
                        }
                    
                    # Wait and retry
                    await asyncio.sleep(1)
                    continue
                
                # Check if confirmed
                if status.confirmation_status is not None:
                    if status.err:
                        return {
                            "signature": str(signature),
                            "status": "failed",
                            "confirmed": False,
                            "error": str(status.err)
                        }
                    else:
                        return {
                            "signature": str(signature),
                            "status": "confirmed",
                            "confirmed": True,
                            "confirmation_status": status.confirmation_status
                        }
                
                # Still processing
                elapsed = datetime.utcnow() - start_time
                if elapsed > timeout:
                    return {
                        "signature": str(signature),
                        "status": "timeout",
                        "confirmed": False,
                        "error": "Transaction confirmation timeout"
                    }
                
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Error monitoring transaction {signature}: {e}")
                return {
                    "signature": str(signature),
                    "status": "error",
                    "confirmed": False,
                    "error": str(e)
                }
    
    async def wait_for_confirmation(
        self,
        signature: Signature,
        timeout_seconds: int = 60
    ) -> bool:
        """
        Wait for transaction confirmation
        
        Args:
            signature: Transaction signature
            timeout_seconds: Timeout in seconds
            
        Returns:
            True if confirmed, False otherwise
        """
        result = await self.monitor_transaction(signature, timeout_seconds)
        return result.get("confirmed", False)
    
    async def get_transaction_status(
        self,
        signature: Signature
    ) -> Optional[Dict[str, Any]]:
        """
        Get current transaction status
        
        Args:
            signature: Transaction signature
            
        Returns:
            Transaction status or None if not found
        """
        await self.connect()
        
        try:
            response = await self.client.get_signature_status(signature, commitment=Confirmed)
            status = response.value
            
            if status is None:
                return None
            
            return {
                "signature": str(signature),
                "confirmation_status": status.confirmation_status,
                "slot": status.slot,
                "err": str(status.err) if status.err else None,
                "confirmed": status.confirmation_status is not None and status.err is None
            }
        except Exception as e:
            logger.error(f"Error getting transaction status: {e}")
            return None

