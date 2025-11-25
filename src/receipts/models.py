"""
Receipt Models

Data models for execution receipts and Arcium receipts.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class ArciumReceipt(BaseModel):
    """
    Arcium receipt for confidential compute verification
    """
    receipt_id: str = Field(..., description="Arcium receipt identifier")
    computation_id: str = Field(..., description="Arcium computation identifier")
    verified: bool = Field(False, description="Whether receipt is verified")
    proof: Optional[str] = Field(None, description="Verification proof")


class ExecutionReceipt(BaseModel):
    """
    Execution receipt for a completed transaction
    """
    intent_id: str = Field(..., description="Original intent ID")
    signature: str = Field(..., description="Transaction signature")
    nullifier: str = Field(..., description="Nullifier for replay guard")
    route_used: str = Field(..., description="Route that was used")
    slices_executed: int = Field(..., description="Number of slices executed")
    timestamp: int = Field(..., description="Unix timestamp of execution")
    status: str = Field(..., description="Execution status")
    proof_references: Optional[Dict[str, Any]] = Field(None, description="References to Arcium proofs if applicable")

