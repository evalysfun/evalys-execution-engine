"""
Relay Selector

Selects routing strategy and relay endpoints for transaction submission.
"""

import random
from typing import List, Optional, Dict, Any
from ..utils.logger import get_logger

logger = get_logger(__name__)


class RelaySelector:
    """
    Selects relay endpoints for transaction routing
    
    Supports:
    - Direct RPC submission
    - Jito bundle submission
    - Single-hop relay (uniform random selection)
    - Multi-hop relay mesh (uniform random per hop)
    """
    
    def __init__(self, relay_pool: Optional[List[str]] = None):
        """
        Initialize relay selector
        
        Args:
            relay_pool: List of relay endpoint URLs (optional)
        """
        self.relay_pool = relay_pool or []
        logger.info(f"RelaySelector initialized with {len(self.relay_pool)} relays")
    
    def select_direct(self) -> Dict[str, Any]:
        """
        Select direct RPC route
        
        Returns:
            Route configuration for direct submission
        """
        return {
            "strategy": "direct",
            "endpoint": None,
            "hops": []
        }
    
    def select_jito(self, jito_url: str) -> Dict[str, Any]:
        """
        Select Jito bundle route
        
        Args:
            jito_url: Jito bundle endpoint URL
            
        Returns:
            Route configuration for Jito submission
        """
        return {
            "strategy": "jito",
            "endpoint": jito_url,
            "hops": []
        }
    
    def select_relay(self) -> Dict[str, Any]:
        """
        Select single-hop relay route (uniform random selection)
        
        Returns:
            Route configuration for single-hop relay
        """
        if not self.relay_pool:
            logger.warning("No relay pool available, falling back to direct")
            return self.select_direct()
        
        # Uniform random selection
        selected_relay = random.choice(self.relay_pool)
        
        logger.debug(f"Selected relay: {selected_relay}")
        
        return {
            "strategy": "relay",
            "endpoint": selected_relay,
            "hops": [selected_relay]
        }
    
    def select_multi_hop(self, num_hops: int = 3) -> Dict[str, Any]:
        """
        Select multi-hop relay route (uniform random per hop)
        
        Args:
            num_hops: Number of hops in the chain
            
        Returns:
            Route configuration for multi-hop relay
        """
        if not self.relay_pool or len(self.relay_pool) < num_hops:
            logger.warning(f"Insufficient relays for {num_hops} hops, falling back to single-hop")
            return self.select_relay()
        
        # Uniform random selection per hop (can repeat)
        hops = [random.choice(self.relay_pool) for _ in range(num_hops)]
        
        logger.debug(f"Selected {num_hops}-hop route: {' -> '.join(hops)}")
        
        return {
            "strategy": "multi_hop",
            "endpoint": hops[0],  # First hop
            "hops": hops
        }


def select_route(
    routing_strategy: str,
    relay_pool: Optional[List[str]] = None,
    jito_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Select route based on routing strategy
    
    Args:
        routing_strategy: "direct" | "jito" | "relay" | "multi_hop"
        relay_pool: List of relay endpoints (for relay strategies)
        jito_url: Jito bundle endpoint (for jito strategy)
        
    Returns:
        Route configuration
    """
    selector = RelaySelector(relay_pool=relay_pool)
    
    if routing_strategy == "direct":
        return selector.select_direct()
    elif routing_strategy == "jito":
        if not jito_url:
            logger.warning("Jito URL not provided, falling back to direct")
            return selector.select_direct()
        return selector.select_jito(jito_url)
    elif routing_strategy == "relay":
        return selector.select_relay()
    elif routing_strategy == "multi_hop":
        return selector.select_multi_hop()
    else:
        logger.warning(f"Unknown routing strategy: {routing_strategy}, using direct")
        return selector.select_direct()

