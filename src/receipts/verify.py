"""
Receipt Verification

Verifies Arcium receipts before execution.
"""

from typing import Optional
from .models import ArciumReceipt
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ReceiptVerificationError(Exception):
    """Raised when receipt verification fails"""
    pass


def verify_arcium_receipt(receipt: Optional[ArciumReceipt]) -> bool:
    """
    Verify Arcium receipt
    
    If receipt is provided, it must be verified before execution.
    Invalid receipt → raise ReceiptVerificationError
    Valid receipt → return True
    No receipt → return True (not required)
    
    Args:
        receipt: Arcium receipt to verify (optional)
        
    Returns:
        True if receipt is valid or not required
        
    Raises:
        ReceiptVerificationError: If receipt is invalid
    """
    if receipt is None:
        # Receipt not required
        logger.debug("No Arcium receipt provided (not required)")
        return True
    
    # Check if receipt is marked as verified
    if not receipt.verified:
        logger.error(f"Arcium receipt {receipt.receipt_id} is not verified")
        raise ReceiptVerificationError(
            f"Arcium receipt {receipt.receipt_id} is not verified"
        )
    
    # TODO: Implement actual receipt verification against Arcium API
    # For now, we trust the verified flag
    # In production, this should:
    # 1. Call Arcium API to verify receipt
    # 2. Verify proof signature
    # 3. Check receipt hasn't been revoked
    
    logger.info(f"Arcium receipt {receipt.receipt_id} verified")
    return True

