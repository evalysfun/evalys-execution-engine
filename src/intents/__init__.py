"""
Intent handling module

Handles intent envelopes, validation, and nullifier management.
"""

from .envelope import IntentEnvelopeV1, validate_intent
from .nullifier import NullifierStore, compute_nullifier

__all__ = [
    "IntentEnvelopeV1",
    "validate_intent",
    "NullifierStore",
    "compute_nullifier",
]

