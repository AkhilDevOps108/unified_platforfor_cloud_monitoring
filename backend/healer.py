from __future__ import annotations

from typing import Any

from k8s import restart_pod, scale_deployment
from monitoring import get_metrics_summary


def run_healing(api_healthy: bool, target_pod: str, deployment: str, namespace: str | None = None) -> dict[str, Any]:
    metrics = get_metrics_summary()
    actions: list[dict[str, Any]] = []

    if not api_healthy and target_pod:
        actions.append(restart_pod(target_pod, namespace=namespace))

    latency = metrics.get("metrics", {}).get("latency_p95_seconds", 0.0)
    cpu = metrics.get("metrics", {}).get("cpu_usage_percent", 0.0)

    if deployment and (latency > 1.0 or cpu > 80.0):
        actions.append(scale_deployment(deployment, replicas=2, namespace=namespace))

    return {
        "success": True,
        "checked": {
            "api_healthy": api_healthy,
            "latency_p95_seconds": latency,
            "cpu_usage_percent": cpu,
        },
        "actions_taken": actions or [{"message": "No healing actions were required."}],
        "metrics_snapshot": metrics,
    }
