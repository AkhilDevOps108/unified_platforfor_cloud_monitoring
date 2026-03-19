from __future__ import annotations

from typing import Any

import requests


PROMETHEUS_BASE_URL = "http://localhost:9090"


def _query_prometheus(query: str, base_url: str = PROMETHEUS_BASE_URL) -> dict[str, Any]:
    try:
        response = requests.get(
            f"{base_url}/api/v1/query",
            params={"query": query},
            timeout=5,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        return {"success": False, "error": str(exc), "query": query}

    result = payload.get("data", {}).get("result", [])
    if not result:
        return {"success": True, "query": query, "value": 0.0, "raw_result": []}

    try:
        value = float(result[0]["value"][1])
    except (KeyError, IndexError, TypeError, ValueError):
        value = 0.0

    return {"success": True, "query": query, "value": value, "raw_result": result}


def get_metrics_summary(base_url: str = PROMETHEUS_BASE_URL) -> dict[str, Any]:
    cpu = _query_prometheus(
        '100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)',
        base_url=base_url,
    )
    request_rate = _query_prometheus('sum(rate(http_requests_total[5m]))', base_url=base_url)
    error_rate = _query_prometheus(
        'sum(rate(http_requests_total{status=~"5.."}[5m]))',
        base_url=base_url,
    )
    latency = _query_prometheus(
        'histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))',
        base_url=base_url,
    )

    success = all(metric.get("success") for metric in [cpu, request_rate, error_rate, latency])
    errors = [metric["error"] for metric in [cpu, request_rate, error_rate, latency] if metric.get("error")]

    return {
        "success": success,
        "metrics": {
            "cpu_usage_percent": round(cpu.get("value", 0.0), 2),
            "request_rate_per_second": round(request_rate.get("value", 0.0), 2),
            "error_rate_per_second": round(error_rate.get("value", 0.0), 2),
            "latency_p95_seconds": round(latency.get("value", 0.0), 3),
        },
        "errors": errors,
    }
