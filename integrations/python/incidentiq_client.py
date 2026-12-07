"""Minimal Python client for reporting incidents from an external service."""

from __future__ import annotations

from typing import Any, Dict, Optional
import httpx


class IncidentIQClient:
    def __init__(self, endpoint: str, api_key: Optional[str] = None, timeout: float = 3.0):
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    async def report(
        self,
        *,
        service_id: str,
        title: str,
        description: str,
        severity: str = "HIGH",
        source_event_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        headers = {"X-IncidentIQ-API-Key": self.api_key} if self.api_key else {}
        payload = {
            "service_id": service_id,
            "title": title,
            "description": description,
            "severity": severity,
            "source_event_id": source_event_id,
            "context": context or {},
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.endpoint}/api/v1/incidents/webhook",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
