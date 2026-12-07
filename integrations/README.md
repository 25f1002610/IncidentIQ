# Connecting an external project

The first integration path is an incident webhook. It is deliberately small: the
external service reports an event and optional structured context, while IncidentIQ
performs investigation and evidence collection through connectors.

## HTTP

Set `INGEST_API_KEY` in the IncidentIQ deployment and send it as
`X-IncidentIQ-API-Key`:

```bash
curl -X POST https://incidentiq.example.com/api/v1/incidents/webhook \
  -H 'Content-Type: application/json' \
  -H 'X-IncidentIQ-API-Key: replace-me' \
  -d '{
    "service_id": "payments-api",
    "title": "Payment gateway timeout",
    "description": "Stripe read timeout exceeded 3 seconds",
    "severity": "HIGH",
    "source_event_id": "payments-2026-12-07-001",
    "context": {
      "environment": "production",
      "region": "ap-south-1",
      "deployment_id": "payments-v42",
      "trace_id": "abc123"
    }
  }'
```

`source_event_id` gives the external system a stable correlation identifier. The
context is retained with the incident for connector and investigation work.

## Python client

Copy `integrations/python/incidentiq_client.py` into the external project (or package
this directory later) and call `IncidentIQClient.report(...)` from an exception or
alert handler. Reporting should be short-timeout and non-blocking so an IncidentIQ
outage does not take down the application being monitored.

For production, keep the API key in the external project's secret manager and place
IncidentIQ behind HTTPS. The current endpoint is for incident ingestion; logs,
metrics, GitHub data, and remediation are added through connectors separately.

## Prometheus

Set `PROMETHEUS_URL` and optionally `PROMETHEUS_TOKEN` in IncidentIQ. The connector
queries `up`, HTTP 5xx rate, and p99 request latency using the registered service ID
as the Prometheus `service` label. Adapt the queries in
`backend/app/integrations/prometheus.py` if your metric labels differ.
