"""
Configuration settings
"""

import os


class Settings:
    """Application settings"""
    
    # Solana RPC
    SOLANA_RPC_URL: str = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    
    # Jito settings
    JITO_URL: str = os.getenv("JITO_URL", "https://mainnet.block-engine.jito.wtf/api/v1/bundles")
    USE_MEV_PROTECTION: bool = os.getenv("USE_MEV_PROTECTION", "true").lower() == "true"
    
    # Execution settings
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    RETRY_DELAY_SECONDS: float = float(os.getenv("RETRY_DELAY_SECONDS", "2.0"))
    DEFAULT_TIMING_JITTER_MS: int = int(os.getenv("DEFAULT_TIMING_JITTER_MS", "1000"))
    
    # Order slicing
    MIN_SLICE_SIZE: float = float(os.getenv("MIN_SLICE_SIZE", "0.01"))
    MAX_SLICE_SIZE: float = float(os.getenv("MAX_SLICE_SIZE", "1.0"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # API settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8004"))
    API_DEBUG: bool = os.getenv("API_DEBUG", "false").lower() == "true"

