from typing import Any, Dict
import httpx

from app.core.config import settings
from app.integrations.base import IncidentConnector


class PrometheusConnector(IncidentConnector):
    """Read a normalized metric snapshot for an incident's service."""

    name = "prometheus"

    async def collect(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        if not settings.PROMETHEUS_URL:
            return {"success": False, "source": self.name, "message": "Prometheus is not configured."}
        service_id = incident.get("service_id", "")
        headers = {"Accept": "application/json"}
        if settings.PROMETHEUS_TOKEN:
            headers["Authorization"] = f"Bearer {settings.PROMETHEUS_TOKEN}"
        queries = {
            "service_up": f'up{{service="{service_id}"}}',
            "http_5xx_rate": f'sum(rate(http_requests_total{{service="{service_id}",status=~"5.."}}[5m]))',
            "http_p99_latency": f'histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket{{service="{service_id}"}}[5m])) by (le))',
        }
        results: Dict[str, Any] = {}
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                for name, query in queries.items():
                    response = await client.get(
                        f"{settings.PROMETHEUS_URL.rstrip('/')}/api/v1/query",
                        params={"query": query}, headers=headers,
                    )
                    response.raise_for_status()
                    body = response.json()
                    if body.get("status") == "success":
                        results[name] = body.get("data", {}).get("result", [])
        except (httpx.HTTPError, ValueError) as exc:
            return {"success": False, "source": self.name, "message": f"Prometheus query failed: {exc}"}
        anomalies = []
        if results.get("service_up") == []:
            anomalies.append(f"No 'up' series found for service '{service_id}'.")
        return {"success": True, "source": self.name, "service_id": service_id,
                "queries": queries, "results": results, "anomalies_detected": anomalies}

    async def verify_recovery(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        evidence = await self.collect(incident)
        return {"verified": evidence.get("success", False) and not evidence.get("anomalies_detected"), "evidence": evidence}
