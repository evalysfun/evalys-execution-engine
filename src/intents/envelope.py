"""
Intent Envelope

Defines the structure and validation for execution intents.
"""

from typing import Optional
from pydantic import BaseModel, Field, validator
from datetime import datetime


class IntentEnvelopeV1(BaseModel):
    """
    Intent envelope for execution requests
    
    Represents a user's intent to execute a transaction on a launchpad.
    """
    intent_id: str = Field(..., description="Unique identifier for this intent")
    user_id: str = Field(..., description="Anonymized user identifier")
    token_mint: str = Field(..., description="Target token mint address")
    launchpad: str = Field(..., description="Launchpad name (pumpfun, bonkfun)")
    action: str = Field(..., description="Action type (buy, sell)")
    amount_sol: float = Field(..., gt=0, description="Total amount in SOL")
    max_slippage_bps: int = Field(..., ge=0, le=10000, description="Maximum slippage in basis points")
    deadline: Optional[int] = Field(None, description="Unix timestamp deadline")
    created_at: int = Field(..., description="Unix timestamp of creation")
    
    @validator("action")
    def validate_action(cls, v):
        """Validate action type"""
        if v not in ["buy", "sell"]:
            raise ValueError("action must be 'buy' or 'sell'")
        return v
    
    @validator("launchpad")
    def validate_launchpad(cls, v):
        """Validate launchpad name"""
        if v not in ["pumpfun", "bonkfun"]:
            raise ValueError("launchpad must be 'pumpfun' or 'bonkfun'")
        return v
    
    @validator("deadline")
    def validate_deadline(cls, v, values):
        """Validate deadline is in the future"""
        if v is not None:
            current_time = int(datetime.utcnow().timestamp())
            if v <= current_time:
                raise ValueError("deadline must be in the future")
        return v


def validate_intent(intent: IntentEnvelopeV1) -> IntentEnvelopeV1:
    """
    Validate intent envelope
    
    Args:
        intent: Intent envelope to validate
        
    Returns:
        Validated intent envelope
        
    Raises:
        ValueError: If validation fails
    """
    # Additional validation beyond Pydantic
    if intent.amount_sol <= 0:
        raise ValueError("amount_sol must be greater than 0")
    
    if intent.max_slippage_bps < 0 or intent.max_slippage_bps > 10000:
        raise ValueError("max_slippage_bps must be between 0 and 10000")
    
    return intent

