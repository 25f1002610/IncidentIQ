from abc import ABC
from typing import Any, Dict


class IncidentConnector(ABC):
    """Boundary for project-specific evidence providers."""

    name = "connector"

    async def collect(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    async def verify_recovery(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError
