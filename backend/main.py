from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from aws import get_ec2_status, start_ec2_instance, stop_ec2_instance
from healer import run_healing
from k8s import list_pods, restart_pod, scale_deployment
from monitoring import get_metrics_summary


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "actions.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("sre-dashboard")

app = FastAPI(title="Unified SRE Control Plane Dashboard")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EC2Request(BaseModel):
    instance_id: str = Field(..., description="EC2 instance ID")
    region_name: str | None = Field(default=None, description="Optional AWS region override")


class RestartPodRequest(BaseModel):
    pod_name: str
    namespace: str | None = None


class ScalePodRequest(BaseModel):
    deployment: str
    replicas: int = Field(..., ge=1, le=20)
    namespace: str | None = None


class HealRequest(BaseModel):
    api_url: str = "http://localhost:8000/health"
    target_pod: str = ""
    deployment: str = ""
    namespace: str | None = None


def _log_action(action: str, payload: dict[str, Any], result: dict[str, Any]) -> None:
    logger.info("%s payload=%s result=%s", action, payload, result)


def _check_api_health(api_url: str) -> bool:
    try:
        response = requests.get(api_url, timeout=5)
        response.raise_for_status()
        return bool(response.json().get("status") == "ok")
    except requests.RequestException:
        return False


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics-summary")
def metrics_summary() -> dict[str, Any]:
    result = get_metrics_summary()
    _log_action("metrics_summary", {}, result)
    return result


@app.post("/ec2/start")
def ec2_start(request: EC2Request) -> dict[str, Any]:
    result = start_ec2_instance(request.instance_id, region_name=request.region_name)
    _log_action("ec2_start", request.model_dump(), result)
    return result


@app.post("/ec2/stop")
def ec2_stop(request: EC2Request) -> dict[str, Any]:
    result = stop_ec2_instance(request.instance_id, region_name=request.region_name)
    _log_action("ec2_stop", request.model_dump(), result)
    return result


@app.post("/ec2/status")
def ec2_status(request: EC2Request) -> dict[str, Any]:
    result = get_ec2_status(request.instance_id, region_name=request.region_name)
    _log_action("ec2_status", request.model_dump(), result)
    return result


@app.get("/pods")
def pods(namespace: str | None = None) -> dict[str, Any]:
    result = list_pods(namespace=namespace)
    _log_action("list_pods", {"namespace": namespace}, result)
    return result


@app.post("/pods/restart")
def pods_restart(request: RestartPodRequest) -> dict[str, Any]:
    result = restart_pod(request.pod_name, namespace=request.namespace)
    _log_action("restart_pod", request.model_dump(), result)
    return result


@app.post("/pods/scale")
def pods_scale(request: ScalePodRequest) -> dict[str, Any]:
    result = scale_deployment(request.deployment, request.replicas, namespace=request.namespace)
    _log_action("scale_pods", request.model_dump(), result)
    return result


@app.post("/heal")
def heal(request: HealRequest) -> dict[str, Any]:
    api_healthy = _check_api_health(request.api_url)
    result = run_healing(
        api_healthy=api_healthy,
        target_pod=request.target_pod,
        deployment=request.deployment,
        namespace=request.namespace,
    )
    enriched_result = {
        **result,
        "checked_api_url": request.api_url,
        "api_healthy": api_healthy,
    }
    _log_action("heal", request.model_dump(), enriched_result)
    return enriched_result
