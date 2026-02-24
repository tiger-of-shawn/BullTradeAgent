from typing import Dict, Any
from .simulated_data import SimulatedDataClient

def create_data_client(config: Dict[str, Any]) -> SimulatedDataClient:
    """Create data client based on configuration."""
    return SimulatedDataClient()