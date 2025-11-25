"""
Nullifier Management

Prevents replay attacks by tracking executed intents.
"""

import hashlib
from typing import Set, Optional
from .envelope import IntentEnvelopeV1
from ..utils.logger import get_logger

logger = get_logger(__name__)


def compute_nullifier(intent: IntentEnvelopeV1) -> str:
    """
    Compute nullifier for an intent
    
    The nullifier is a deterministic hash of intent fields that uniquely
    identifies this execution attempt. Same nullifier = same execution.
    
    Args:
        intent: Intent envelope
        
    Returns:
        Nullifier string (hex digest)
    """
    # Combine fields that uniquely identify this execution
    nullifier_input = (
        f"{intent.intent_id}:"
        f"{intent.user_id}:"
        f"{intent.token_mint}:"
        f"{intent.amount_sol}:"
        f"{intent.created_at}"
    )
    
    # Compute SHA-256 hash
    nullifier = hashlib.sha256(nullifier_input.encode()).hexdigest()
    
    logger.debug(f"Computed nullifier for intent {intent.intent_id}: {nullifier[:16]}...")
    
    return nullifier


class NullifierStore:
    """
    In-memory nullifier store
    
    Tracks executed intents to prevent replays.
    In production, this should be replaced with a persistent store (Redis, database).
    """
    
    def __init__(self):
        """Initialize nullifier store"""
        self._nullifiers: Set[str] = set()
        logger.info("NullifierStore initialized (in-memory)")
    
    def check(self, nullifier: str) -> bool:
        """
        Check if nullifier exists (replay detected)
        
        Args:
            nullifier: Nullifier to check
            
        Returns:
            True if nullifier exists (replay), False otherwise
        """
        exists = nullifier in self._nullifiers
        if exists:
            logger.warning(f"Replay detected: nullifier {nullifier[:16]}...")
        return exists
    
    def add(self, nullifier: str) -> None:
        """
        Add nullifier to store
        
        Args:
            nullifier: Nullifier to add
        """
        self._nullifiers.add(nullifier)
        logger.debug(f"Added nullifier: {nullifier[:16]}...")
    
    def commit(self, nullifier: str) -> None:
        """
        Commit nullifier (same as add, but semantically indicates persistence)
        
        Args:
            nullifier: Nullifier to commit
        """
        self.add(nullifier)
        logger.info(f"Committed nullifier: {nullifier[:16]}...")
    
    def clear(self) -> None:
        """Clear all nullifiers (for testing)"""
        count = len(self._nullifiers)
        self._nullifiers.clear()
        logger.info(f"Cleared {count} nullifiers")

